from langgraph.graph import StateGraph, END, START 
from typing import TypedDict, Dict, Any, List
from context_generator import get_model_intent, label_map, chroma_results, hardcoded_intent_checker
from llm.call_ai import Qwen, Llama
from ground_searcher import web_search, ResContainer, SearchContainer
import asyncio
from cleaner import clean_text
import logging
from dotenv import load_dotenv
import os
from asyncio import Semaphore
from langchain_core.tools import tool,BaseTool
import ollama
import uuid
from dataclasses import asdict, is_dataclass
from serpapi import GoogleSearch, serp_api_client_exception
from tavily import TavilyClient


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()
SERP_KEY = os.getenv("SERP_API_KEY")
TAVILY_KEY = os.getenv("TAVILY_API_KEY")

if not SERP_KEY or not TAVILY_KEY:
    raise Exception("Either tavily or Serp api keys are not set!")

RATE_LIMIT_SEMAPHORE = Semaphore(3)
SEARCH_SEMAPHORE = Semaphore(2)

def to_serializable(obj):
    if is_dataclass(obj):
        return asdict(obj)
    elif isinstance(obj, list):
        return [to_serializable(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: to_serializable(v) for k, v in obj.items()}
    return obj

# ---- STATE ----
class UserIntentAgentState(TypedDict):
    user_input: str
    qwen_resp: str
    llama_resp: Any
    final_intent: str
    web_search: str
    context: str
    current_prompt: str
    called_tools: list
    loop_back: bool
    tool_results: List
    errors: Dict[Any, Any]

qwen = Qwen(temperature=0.7)

@tool
async def search_delegator_node(query: str) -> str:
    """
    Search for health-related information.
    """
    logger.info(f"🔍 SEARCH TOOL CALLED with query: '{query}'")
    
    try:
        result = await web_search(query=query)
        if result:
            return result
        else:
            logger.warning("Cannot search>>")      
    except:
        return "Could not search the web right now"
     
# ---- INTENT FINDER NODE ----
async def intent_finder_node(state: UserIntentAgentState) -> UserIntentAgentState:
    logger.info("Request received, querying for matching labels")
    
    model_label = await get_model_intent(state["user_input"])
    result = await chroma_results(state["user_input"])
    chroma_label = result["label"]
    hardcoded_label = await hardcoded_intent_checker(state["user_input"])
    
    from collections import defaultdict
    votes = {model_label: 0.5, chroma_label: 0.3, hardcoded_label: 0.2}
    tally = defaultdict(float)
    for label, weight in votes.items():
        tally[label] += weight
    
    sorted_votes = sorted(tally.items(), key=lambda x: x[1], reverse=True)
    final_label, _ = sorted_votes[0]
    
    state["final_intent"] = final_label
    state["context"] = await context_generator(state)
    
    state["current_prompt"] = f""" 
    The user's question is: "{state['user_input']}".
    The classification and context of their question: {state['context']}.
    If you need more information, use the search_delegator_node tool. 
    Otherwise, provide direct advice.
    """
    return state

# ---- CONTEXT GENERATOR ----
async def context_generator(state: UserIntentAgentState) -> str:
    topic = state["final_intent"]
    if topic == "invalid":
        return "The request may not be health-related, cross check this first then ask them humbly to rephrase with focus on mental wellbeing, nutrition, or fitness if this is true."
    else:
        return topic

tools_arr = [
    {
        "type": "function",
        "function": {
            "name": "search_delegator_node",
            "description": "Search a query on the internet",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The query to search on the internet",
                    },
                },
                "required": ["query"],
            },
        },
    }
]


class LLAMA_INSTANCE:
    def __init__(self, tools: List[Dict]=None, model: str ="llama3.2:1b"):
        self.tools = tools
        self.model = model
        self.max_memory=5
        self.conversation = [
            {"role": "system", "content": (
                "You are a health assistant. "
                "You are to engage in a conversation with the user giving advice on health, use tools where appropriate"
            )}
        ]
        
        
    def call_ollama(self, question: str):
        new_conversation = {"role": "user", "content": question}
        self.conversation.append(new_conversation)
        self.trim_memory()
        response = ollama.chat(
                model=self.model,
                tools=self.tools,
                messages=self.conversation
            )
        
        self.conversation.append(response["message"])
        
        #reduce excess in-memory conversation stored
        self.trim_memory()
        return response
   
    def reset_memory(self):
        self.conversation = [
            {"role": "system", "content": (
                "You are a health assistant. "
                "You are to engage in a conversation with the user giving advice on health"
            )}
        ]
        
    def trim_memory(self):
        if len(self.conversation) > self.max_memory:
            logger.info(f"Memory limit ({self.max_memory} length size) exceeded for llm instance, triming...")
            system_prompt = self.conversation[0]
            self.conversation = [system_prompt] + self.conversation[-self.max_memory]          
    
#A single llama instance
llama_instance = LLAMA_INSTANCE(tools=tools_arr)

# ---- SIMPLIFIED LLAMA NODE ----
async def llama_resp_node(state: UserIntentAgentState) -> UserIntentAgentState:
    
    response = llama_instance.call_ollama(question=state["current_prompt"])
    state["llama_resp"] = response["message"]
    logger.info(f"llama resp: {state["llama_resp"]}")
    if "tool_calls" in response["message"] or "ToolCall" in response["message"]:
        state["loop_back"] = True
    else:
        state["loop_back"] = False
    
    return state

# ---- TOOL CALLER ----
async def tool_caller(state: UserIntentAgentState) -> UserIntentAgentState:
    
    tool_obj = state["llama_resp"].get("tool_calls", [])[0]
    tool_name = tool_obj.function.name
    arguments = tool_obj.function.arguments
    print("Tool called")
    
    tool_res = None
    tool_instance = globals().get(tool_name)
    
    if isinstance(tool_instance, BaseTool):
        try:
            # Use the .invoke() method to call the tool
            logger.info(f"Invoking tool {tool_name} with arguments: {arguments}")
            tool_res = await tool_instance.ainvoke(arguments)
        except Exception as e:
            logger.error(f"Error invoking tool {tool_name}: {e}")
            tool_res = f"Error: Could not execute tool {tool_name}. {e}"
    else:       
        # Fallback to direct function call if it's not a BaseTool
        if tool_name in globals():
            tool_func = globals()[tool_name]
            if asyncio.iscoroutinefunction(tool_func):
                tool_res = await tool_func(**arguments)
            else:
                tool_res = tool_func(**arguments)
        else:
            tool_res = f"Tool '{tool_name}' not found."
    
    this_tool = {
        "id": str(uuid.uuid4()),
        "tool_name": tool_name,
        "args": arguments,
        "output": tool_res,
    }
    
    state["tool_results"] = state["tool_results"].append(this_tool)
    followup_prompt = f"""The tool returned: {state["last_tool_result"]}.
Now, based on this result, provide a final answer to the user's question: {state["user_input"]}
"""

    
    state["current_prompt"] = followup_prompt
    logger.info(f"CURRENT PROMPT: {state["current_prompt"]}")
    
    response = llama_instance.call_ollama(question=state["current_prompt"])
    
    state["llama_resp"] = to_serializable(response["message"])
    
    state.setdefault("called_tools", []).append(this_tool)
    state["last_tool_result"] = tool_res
    if "tool_calls" not in state["llama_resp"] or this_tool in state["called_tools"]:
       state["loop_back"] = False
    else:
        state["loop_back"]= True
        
    return state

# ---- LOOP BACK NODE ----
async def loop_back_node(state: UserIntentAgentState) -> tuple[UserIntentAgentState, str]:
    if state.get("loop_back") and "tool_calls" in state["llama_resp"]:
        # call the tool
        state = await tool_caller(state)
        
        return state
    
def loop_back_condition(state: UserIntentAgentState) -> str:
    if state.get("loop_back"):
        logger.info(f"going on with tool calls, i.e continue at the loop_back_condition")
        return "continue"
    logger.info(f"stopping the tool calls, i.e end at the loop_back_condition")
    return "done"


# ---- HEAD AGENT NODE ----
async def head_agent_node(state: UserIntentAgentState) -> UserIntentAgentState:
    tool_results_str = '\n'.join(str(result) for result in state["tool_results"])
    state["current_prompt"] = f"""The user's question is {state["user_input"]}. The RAG aiding tools and external sources search gave these results:  {tool_results_str}.
Now, based on this result, provide a final answer to the user's question: {state["user_input"]}
"""

    llama_instance2 = LLAMA_INSTANCE()
    state["llama_resp"] = llama_instance2.call_ollama(question=state["current_prompt"])
    logger.info(f"🏁 Final response: {state.get('llama_resp', 'No response')}")
    return state

# ---- BUILD GRAPH ----
workflow = StateGraph(UserIntentAgentState)
workflow.add_node("intent_finder_node", intent_finder_node)
workflow.add_node("llama_resp_node", llama_resp_node)
workflow.add_node("loop_back_node", loop_back_node)
workflow.add_node("head_agent", head_agent_node)

workflow.add_edge(START, "intent_finder_node")
workflow.add_edge("intent_finder_node", "llama_resp_node")
workflow.add_edge("llama_resp_node", "loop_back_node")

workflow.add_conditional_edges(
    "loop_back_node",
    loop_back_condition,
    {
    "continue": "llama_resp_node",
     "done": "head_agent"
     }
)

workflow.add_edge("head_agent", END)

app = workflow.compile()

# ---- MAIN EXECUTION ----
async def main():
    input_state = {
        "user_input": "find for me the best natural nutritious foods or intakes for body and bone growth",
        "qwen_resp": "",
        "llama_resp": "",
        "final_intent": "",
        "web_search": {},
        "context": "",
        "current_prompt": "",
        "errors": {},
        "called_tools": [],
        "loop_back": False,
        "last_tool_result": None
    }
    
    logger.info("🚀 Starting health assistant workflow...")
    final_state = await app.ainvoke(input_state)
    
    logger.info("\n" + "="*50)
    logger.info("FINAL RESULT:")
    logger.info("="*50)
    logger.info(f"User Input: {final_state['user_input']}")
    logger.info(f"Intent: {final_state['final_intent']}")
    logger.info(f"Response: {final_state['llama_resp']}")
    if final_state.get('errors'):
        logger.info(f"Errors: {final_state['errors']}")
    logger.info("="*50)
    
    return final_state

if __name__ == "__main__":
    final_state = asyncio.run(main())

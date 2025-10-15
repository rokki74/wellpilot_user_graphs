from langgraph.graph import StateGraph, END, START 
from typing import TypedDict, Dict, Any, List
from context_generator import get_model_intent, label_map, chroma_results, hardcoded_intent_checker
from llm.call_ai import QWEN_LLM, SMOLL_LLM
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
    qwen_resp: Any
    final_intent: str
    web_search: str
    context: str
    current_prompt: str
    loop_back: bool
    errors: Dict[Any, Any]

qwen = QWEN_LLM(temperature=0.7)
 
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
    
qwen_instance=QWEN_LLM()

async def qwen_resp_node(state: UserIntentAgentState) -> UserIntentAgentState:
    response = qwen_instance.call_ollama(question=state["current_prompt"])
    state["qwen_resp"] = response["message"]
    logger.info(f"qwen resp: {state["qwen_resp"]}")
    
    return state

# ---- HEAD AGENT NODE ----
async def head_agent_node(state: UserIntentAgentState) -> UserIntentAgentState:
    logger.info(f"🏁 Final response: {state.get('qwen_resp', 'No response')}")
    return state

# ---- BUILD GRAPH ----
workflow = StateGraph(UserIntentAgentState)
workflow.add_node("intent_finder_node", intent_finder_node)
workflow.add_node("qwen_resp_node", qwen_resp_node)
workflow.add_node("head_agent", head_agent_node)

workflow.add_edge(START, "intent_finder_node")
workflow.add_edge("intent_finder_node", "qwen_resp_node")
workflow.add_edge("qwen_resp_node", "head_agent")
workflow.add_edge("head_agent", END)

app = workflow.compile()

async def ask_health_graph(health_question:str):
    input_state = {
        "user_input": health_question,
        "qwen_resp": "",
        "final_intent": "",
        "web_search": {},
        "context": "",
        "current_prompt": "",
        "errors": {},
    }
    
    logger.info("🚀 Starting health assistant workflow...")
    final_state = await app.ainvoke(input_state)
    
    logger.info("\n" + "="*50)
    logger.info("FINAL RESULT:")
    logger.info("="*50)
    logger.info(f"User Input: {final_state['user_input']}")
    logger.info(f"Intent: {final_state['final_intent']}")
    logger.info(f"Response: {final_state['qwen_resp']}")
    if final_state.get('errors'):
        logger.info(f"Errors: {final_state['errors']}")
    logger.info("="*50)
    
    return final_state["qwen_resp"]


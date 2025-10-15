from typing import List, Dict, Callable
import logging
import ollama
from langchain_core.tools import tool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ====================================
# STEP 1: Define tools
# ====================================

@tool
def add_two_numbers(a: int, b: int) -> int:
    """
    A function that takes in two numbers and returns their sum.

    Args:
        a (int): The first number.
        b (int): The second number.

    Returns:
        int: The sum of a and b.
    """
    return a + b


# ✅ Register all tools here for easier management
tool_registry: Dict[str, Callable] = {
    "add_two_numbers": add_two_numbers
}

# JSON schema for Ollama
tools_arr = [
    {
        "type": "function",
        "function": {
            "name": "add_two_numbers",
            "description": "Adds two numbers and returns their sum.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "The first number"},
                    "b": {"type": "number", "description": "The second number"},
                },
                "required": ["a", "b"],
            },
        },
    }
]


# ====================================
# STEP 2: Base LLM class
# ====================================

class BaseOllamaLLM:
    def __init__(self, model: str, tools: List[Dict] = None, thinking: bool = False):
        self.model = model
        self.tools = tools or []
        self.thinking = thinking
        self.max_memory = 5
        self.conversation = [
            {
                "role": "system",
                "content": (
                    "You are a health assistant. "
                    "You are to engage in a conversation with the user giving advice on health, "
                    "and use tools where appropriate."
                )
            }
        ]

    # ---------- Utility ----------
    def trim_memory(self):
        if len(self.conversation) > self.max_memory:
            logger.info(f"Memory limit exceeded, trimming conversation history...")
            system_msg = self.conversation[0]
            self.conversation = [system_msg] + self.conversation[-self.max_memory:]

    def reset_memory(self):
        self.conversation = [self.conversation[0]]

    # ---------- Core ----------
    def call_ollama(self, question: str):
        self.conversation.append({"role": "user", "content": question})
        self.trim_memory()

        response = ollama.chat(
            model=self.model,
            tools=self.tools,
            messages=self.conversation,
            think=self.thinking
        )

        message = response.get("message", {})
        self.conversation.append(message)

        # ✅ Handle tool calls manually
        if "tool_calls" in message:
            for call in message["tool_calls"]:
                fn_name = call["function"]["name"]
                args = call["function"]["arguments"]

                logger.info(f"Tool call detected → {fn_name}({args})")

                if fn_name in tool_registry:
                    result = tool_registry[fn_name](**args)
                    logger.info(f"Result from {fn_name}: {result}")

                    # Append result back to conversation
                    self.conversation.append({
                        "role": "tool",
                        "name": fn_name,
                        "content": str(result)
                    })

                    # Ask the model to continue with the result
                    followup = ollama.chat(
                        model=self.model,
                        messages=self.conversation
                    )
                    self.conversation.append(followup["message"])
                    return followup

        # No tool call, return normal response
        return response


# ====================================
# STEP 3: Define models
# ====================================

class SMOLL_LLM(BaseOllamaLLM):
    def __init__(self, tools=None):
        super().__init__(model="smollm2:360m", tools=tools)


class QWEN_LLM(BaseOllamaLLM):
    def __init__(self, tools=None):
        super().__init__(model="qwen3:0.6b", tools=tools, thinking=True)


# ====================================
# STEP 4: Run example
# ====================================

if __name__ == "__main__":
    qwen_instance = QWEN_LLM(tools=tools_arr)
    smoll_instance = SMOLL_LLM(tools=tools_arr)

    question = "Help me find the sum of 256 and 120"
    logger.info("🧠 Asking Qwen LLM...")
    output_1 = qwen_instance.call_ollama(question)
    logger.info(f"Qwen output:\n{output_1}")

    logger.info("🧠 Asking Smoll LLM...")
    output_2 = smoll_instance.call_ollama(question)
    logger.info(f"Smoll output:\n{output_2}")






result = tool_registry[fn_name].invoke(args)
import os
logger.info(f"Running {model_class.__name__} in process PID={os.getpid()}")
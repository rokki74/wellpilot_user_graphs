from ollama import AsyncClient
import logging
from cleaner import clean_text
import os
import requests
from typing import Optional, List
from pydantic import Field, SecretStr
from langchain_core.language_models import LLM
from pydantic import PrivateAttr
import httpx
from dotenv import load_dotenv

load_dotenv()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Llama:
    def __init__(self, model:str="llama3.2:1b", temperature:float=0.7, num_predict: int=2000):
        self.model=model
        self.temperature=temperature
        self.num_predict=num_predict
        self.client = AsyncClient()
        
    async def prompt_llama_once(self, user_input: str) -> str:
        """Run Llama once and return the full response (non-streaming)."""
        try:
            
            response = await self.client.generate(
                model=self.model,
                prompt=user_input,
                options={
                    "temperature": self.temperature,
                    "num_predict": self.num_predict
                }
            )
            return response.get("response", "")
        except Exception as e:
            logger.error(f"Llama operation failed: {e}")
            raise


    async def prompt_llama_stream(self, user_input: str):
        """Run Llama and stream the response chunk by chunk (async generator)."""
        try:
            result=[]
            async for part in await self.client.generate(
                model=self.model,
                prompt=user_input,
                stream=True,
                options={
                    "temperature": self.temperature,
                    "num_predict": self.num_predict
                }
            ):
                #yield part{"response"}
              result.append(part["response"])
            return "".join(result)
        except Exception as e:
            logger.error(f"Llama operation failed: {e}")
            raise


        #     async for chunk in prompt_llama_stream(user_prompt):
        #         print(chunk, end="", flush=True)
        #     end_time=time.perf_counter()
        #     time_taken=end_time-start
        #     print(f"Time taken for resp: {time_taken}")
        #     print()
        # else:
        #     print("Llama's Response (full):")
        #     start=time.perf_counter()
        #     response = await prompt_llama_once(user_prompt)
        #     print(response)

class Gemma:
    def __init__(self, model:str="gemma3", temperature:float=0.7, num_predict:int=2000):
        self.temperature=temperature
        self.model=model
        self.num_predict=num_predict
        self.client = AsyncClient()
    
    async def run_gemma(self, user_input: str) -> str:
        try:
            response = await self.client.generate(
                model=self.model,
                prompt=user_input,
                options={
                    "temperature": self.temperature,
                    "num_predict": self.num_predict
                }
            )
            return response.get("response", "")
        except Exception as e:
            logger.error(f"Gemma operation failed: {e}")
            raise

class Qwen:
    def __init__(self, model:str="qwen2:0.5b", temperature:float=0.7, num_predict:int=2000):
        self.temperature=temperature
        self.model=model
        self.num_predict=num_predict
        self.client = AsyncClient()
    
    async def ask_Qwen(self, user_input: str) -> str:
        try:
            response = await self.client.generate(
                model=self.model,
                prompt=user_input,
                options={
                    "temperature": self.temperature,
                    "num_predict": self.num_predict
                }
            )
            return response.get("response", "")
        except Exception as e:
            logger.error(f"Qwen operation failed: {e}")
            raise        

    
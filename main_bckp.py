# main.py - Clean FastAPI Application
from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Any, Optional, List
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import time
import logging
import asyncio
from my_workflows.graph_one import prompt_graph
from sqlmodel import Field, SQLModel, create_engine, Session, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.dialects.mysql import MEDIUMTEXT, TEXT
from urllib.parse import urljoin, urlparse
from dotenv import load_dotenv
import os
from llm.call_ai import QWEN_LLM, SMOLL_LLM

load_dotenv()
#ENV variables
MYSQL_URL = os.getenv("MYSQL_URL")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Health & Wellness Assistant API",
    description="AfyaPilot - Promoting health and wellbeing through soft solutions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ----------------- DATABASE -----------------
engine = create_engine(MYSQL_URL, echo=False)
class user_mission_table(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_name: Optional[str] = Field(sa_column_kwargs={"type_": TEXT})
    duration: Optional[int] = Field(sa_column_kwargs={"type_": int})
    category: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    date: datetime = Field(default_factory=datetime.utcnow)
    bmi: Optional[int] = Field(sa_column_kwargs={"type_": int})
    description: Optional[str] = Field(sa_column_kwargs={"type_": MEDIUMTEXT})
    allergens: Optional[List[str]] = Field(sa_column_kwargs={"type_": MEDIUMTEXT})

def init_db():
    SQLModel.metadata.create_all(engine)

def save_to_mysql(page: user_mission_table):
    with Session(engine) as session:
        try:
            session.add(page)
            session.commit()
        except IntegrityError:
            session.rollback()



# Import your services with error handling
try:
    from services.web_scraper.web_scrap import validate_into_health, cache_health_data
    WEB_SCRAPER_AVAILABLE = True
except ImportError:
    WEB_SCRAPER_AVAILABLE = False
    logging.warning("Web scraper services not available")

try:
    from services.weather.weather_config import get_weather, WeatherResponse
    WEATHER_AVAILABLE = True
except ImportError:
    WEATHER_AVAILABLE = False
    logging.warning("Weather services not available")

# Try to import from cld module (handle if it doesn't exist)
try:
    from cld.langgraph_workflow import process_health_query
    CLD_AVAILABLE = True
except ImportError:
    CLD_AVAILABLE = False
    logging.warning("cld.langgraph_workflow not available - /ask_ai endpoint will be disabled")

# ========================================
# PYDANTIC MODELS
# ========================================
class CacheRequest(BaseModel):
    cache_query: str

class PromptRequest(BaseModel):
    prompt: str

class SimilarityTestRequest(BaseModel):
    text1: str
    text2: str
    threshold: float = 0.7
class user_mission_model(BaseModel):
    mission_name: Optional[str]
    category: Optional[str]
    height: Optional[float]
    weight: Optional[float]
    description: Optional[str]
    allergens: Optional[List[str]]


# ========================================
# SERVICES
# =======================================
async def get_mission_context_from_desc(user_id, description, bmi, allergens, duration, category):
    """
    Generates a context prompt for a user's mission, handling missing or invalid data gracefully.
    """
    
    context_clauses = []

    context_clauses.append(f"This is a mission context for user ID {user_id}. The user's goals are:")

    if allergens and allergens.strip():
        context_clauses.append(f"They are allergic to {allergens}.")

    if category and category.strip():
        context_clauses.append(f"They are interested in {category}.")
    else:
        context_clauses.append("Their mission does not have a specific category.")

    if bmi and bmi > 0:
        context_clauses.append(f"Their current BMI is {bmi}.")

    if description and description.strip():
        context_clauses.append(f"The mission is to {description}.")

    valid_duration = duration if duration and duration > 0 else 6
    context_clauses.append(f"They want to achieve this within {valid_duration} months.")
    
    final_prompt = " ".join(context_clauses)
    
    return final_prompt.lower()

# ========================================
# CORE ENDPOINTS
# =======================================

@app.get("/", tags=["Info"])
def home():
    """Welcome endpoint with service status"""
    return {
        "message": "Promoting health and wellbeing through soft solutions, AfyaPilot is built just for that!",
        "version": "1.0.0",
        "status": "healthy",
        "services": {
            "ai_assistant": "not testing",
            "weather": WEATHER_AVAILABLE,
            "web_scraper": WEB_SCRAPER_AVAILABLE,
            "cld_workflow": CLD_AVAILABLE
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health", tags=["Info"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uptime": "operational"
    }
   
 
@app.post("/submit-mission")
async def create_user_mission(user_mission: user_mission_model):
    username, age, category, duration, description, weight, height, allergens = user_mission
    bmi: Optional[float] = weight/height
    mission_context = await get_mission_context_from_desc(description, bmi, allergens, duration, category)
    
    user_id = await get_userId_from_username(username)
    final_mission = dict(user_id, age, category, duration, description, weight, height, bmi, allergens, mission_context)

    try:
        if save_to_mysql(final_mission):
            logger.info(f"User mission saved successfully! mission: {user_mission}")
            return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Item already exists in the list."}
            )
        else:
            logger.warning(f"The user mission couldn't be saved into the database unfortunately")
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "sorry, could not register your mission, try again later"}
            )
    except Exception as e:
        logger.error(f"An error occured when trying to save to mysql database: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": "sorry, could not register your mission, try again later"}
        )

# ========================================
# WEATHER SERVICE
# ========================================
if WEATHER_AVAILABLE:
    @app.get("/weather", response_model=WeatherResponse, tags=["Weather"])
    async def get_weather_info():
        """Get current weather information for Nairobi"""
        try:
            return get_weather("Nairobi")
        except Exception as e:
            logger.error(f"Weather service error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Weather service unavailable: {str(e)}")
else:
    @app.get("/weather", tags=["Weather"])
    async def get_weather_unavailable():
        """Weather service unavailable"""
        return {
            "error": "Weather service not available",
            "message": "Weather service module not found",
            "status": "unavailable",
            "timestamp": datetime.now().isoformat()
        }

# ========================================
# WEB SCRAPING & CACHING
# ========================================
if WEB_SCRAPER_AVAILABLE:
    @app.post("/cache-data", tags=["Data Management"])
    async def cache_data_endpoint(request: CacheRequest):
        """Cache health-related data from web scraping"""
        try:
            validated_query, validation_level = validate_into_health(request.cache_query)
            logger.info(f"Validation level: {validation_level}")
            logger.info(f"Final validated query: {validated_query}")
            
            response = await cache_health_data(validated_query)
            logger.info(f"Cache response: {response}")
            
            resp = {
                "status": "success",
                "validated_query": validated_query,
                "validation_level": validation_level,
                "cache_response": response,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"web scrap resp: {resp}")
            return resp
            
        except Exception as e:
            logger.error(f"Cache data error: {str(e)}")
            return {
                "status": "error", 
                "message": str(e),
                "timestamp": datetime.now().isoformat()
            }
else:
    @app.post("/cache-data", tags=["Data Management"])
    async def cache_data_unavailable(request: CacheRequest):
        """Web scraper unavailable"""
        return {
            "error": "Web scraper service not available",
            "message": "Web scraper module not found",
            "status": "unavailable",
            "timestamp": datetime.now().isoformat()
        }

# ========================================
# AI/LLM ENDPOINTS
# ========================================

@app.post("/generate", tags=["AI Assistant"])
async def generate_health_response(request: PromptRequest):
        """Generate comprehensive health response using full AI workflow"""
        start_time = time.time()
        
        try:
            logger.info(f"Processing query: {request.prompt[:100]}...")
            
            # Use the full AI workflow
            result = await prompt_graph(request.prompt)
            
            # Add processing time
            result["api_processing_time"] = time.time() - start_time
            
            logger.info(f"✅ Response generated in {result['api_processing_time']:.2f}s")
        
            return result
            
        except Exception as e:
            logger.error(f"Generate endpoint error: {str(e)}")
            return {
                "error": str(e),
                "message": "Something went wrong while generating the response, fffffffffffffufffffffffuuuuucccccc.",
                "status": "error",
                "timestamp": datetime.now().isoformat(),
                "api_processing_time": time.time() - start_time
            }


@app.post("/generate-sample", tags=["AI Assistant"])
async def generate_unavailable(request: PromptRequest):
        """AI service unavailable"""
        return {
            "error": "AI service not available",
            "message": "AI service modules not found. Please check llm.call_ai import.",
            "status": "unavailable",
            "timestamp": datetime.now().isoformat()
        }

# ========================================
# OLLAMA SETUP AND MANAGEMENT
# ========================================
@app.get("/ollama-status", tags=["AI Assistant"])
async def check_ollama_status():
    """Check if Ollama is running and what models are available"""
    try:
            from llm.deprecated_call_ai import check_ollama_connection, get_available_models
            
            is_running = await check_ollama_connection()
            available_models = await get_available_models() if is_running else []
            
            return {
                "ollama_running": is_running,
                "available_models": available_models,
                "recommended_model": "gemma3:latest",
                "status": "healthy" if is_running else "offline",
                "setup_instructions": {
                    "install": "Download from https://ollama.ai",
                    "start": "Run 'ollama serve' in terminal",
                    "install_model": "Run 'ollama pull gemma3:latest' to get the recommended model"
                } if not is_running else None,
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        return {
            "error": str(e),
            "message": "Failed to check Ollama status",
            "timestamp": datetime.now().isoformat(),
            "error": "AI service not available",
            "message": "Cannot check Ollama status without AI modules",
            "timestamp": datetime.now().isoformat()
        }

# ========================================
# SIMPLE ENDPOINTS FOR TESTING
# ========================================
@app.post("/simple-chat", tags=["AI Assistant"])
async def simple_chat(request: PromptRequest):
    """Simple chat endpoint that works even if external services fail"""
    try:
            try:
                result = await prompt_graph(request.prompt)
                print(f"process_health_query_full's resp: {result}")
                return result
            except Exception as e:
                logger.warning(f"Full workflow failed: {str(e)}, trying direct Ollama")
                
                # Fallback to direct Ollama call
                from llm.deprecated_call_ai import AsyncOllamaClient
                async with AsyncOllamaClient() as client:
                    response = await client.generate_content(
                        model="gemma3:latest",
                        prompt=f"Please provide a helpful response to this question: {request.prompt}",
                        temperature=0.7,
                        max_tokens=1000
                    )
                    print(f"response from direct call to ollama as fallback: {response}")
                    return {
                        "response": response,
                        "status": "success_fallback",
                        "message": "Used direct Ollama without search/similarity",
                        "timestamp": datetime.now().isoformat()
                    }
            
    except Exception as e:
        logger.error(f"Simple chat error: {str(e)}")
        return {
            "error": str(e),
            "message": "All AI services failed",
            "status": "error",
            "timestamp": datetime.now().isoformat()
        }

# ========================================
# ERROR HANDLERS
# ========================================
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler"""
    return {
        "error": "HTTP Exception",
        "status_code": exc.status_code,
        "detail": exc.detail,
        "timestamp": datetime.now().isoformat(),
        "path": str(request.url)
    }

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """General exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return {
        "error": "Internal Server Error",
        "message": "An unexpected error occurred",
        "timestamp": datetime.now().isoformat(),
        "path": str(request.url),
        "exception_type": type(exc).__name__
    }

# ========================================
# STARTUP EVENT
# ========================================
@app.on_event("startup")
async def startup_event():
    """Log service availability on startup"""
    logger.info("=== AfyaPilot Health Assistant Starting ===")
    logger.info(f"AI Assistant Available: ")
    logger.info(f"Weather Service Available: {WEATHER_AVAILABLE}")
    logger.info(f"Web Scraper Available: {WEB_SCRAPER_AVAILABLE}")
    logger.info(f"CLD Workflow Available: {CLD_AVAILABLE}")
    logger.info("=== Startup Complete ===")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field as PydanticField, EmailStr
from typing import Any, Optional, List
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, date
import logging
import os
from sqlmodel import Field, SQLModel, create_engine, Session, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.dialects.mysql import MEDIUMTEXT, TEXT
from sqlalchemy import Column
from dotenv import load_dotenv
from first_user_graph import ask_health_graph
from fastapi import Body

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

load_dotenv()
MYSQL_URL = os.getenv("MYSQL_URL")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Health & Wellness Assistant API",
    description="AfyaPilot - Promoting health and wellbeing through soft solutions",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- DATABASE -----------------
engine = create_engine(MYSQL_URL, echo=False)

# NEW: User table to store user details
class users_table(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password_hash: str 
    name: Optional[str] = None
    email: Optional[str] = Field(unique=True, index=True)
    phone: Optional[str] = Field(unique=True)
    location: Optional[str] = None
    birthday: date
    registration_date: datetime = Field(default_factory=datetime.utcnow)

# Existing user mission table with foreign key
class user_mission_table(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_name: Optional[str]
    duration: Optional[int] = None
    category: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    bmi: Optional[float] = None
    description: Optional[str] = Field(sa_column=Column(MEDIUMTEXT))
    allergens: Optional[str] = None # allergens should be a single string for simplicity
    date: datetime = Field(default_factory=datetime.utcnow)
    
    # Foreign key to link to the users_table
    user_id: Optional[int] = Field(default=None, foreign_key="users_table.id")

def init_db():
    SQLModel.metadata.create_all(engine)

def get_user_id_from_username(username: str) -> Optional[int]:
    """Retrieves a user's ID from the database based on their username."""
    with Session(engine) as session:
        user = session.exec(select(users_table).where(users_table.username == username)).first()
        return user.id if user else None

def save_to_mysql(data: SQLModel) -> tuple[bool, Any]:
    """Saves a SQLModel object to the database."""
    with Session(engine) as session:
        try:
            session.add(data)
            session.commit()
            session.refresh(data)
            return True, data.id
        except IntegrityError:
            session.rollback()
            return False, None
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving to database: {e}")
            return False, None

# Run database initialization at startup
@app.on_event("startup")
def on_startup():
    init_db()


# ========================================
# PYDANTIC MODELS
# ========================================
class user_mission_model(BaseModel):
    username: str
    mission_name: Optional[str]
    category: Optional[str]
    height: Optional[float]
    weight: Optional[float]
    description: Optional[str]
    allergens: Optional[str]
    duration: Optional[int]
class CacheRequest(BaseModel):
    cache_query: str

class PromptRequest(BaseModel):
    prompt: str

class SimilarityTestRequest(BaseModel):
    text1: str
    text2: str
    threshold: float = 0.7
    
class UserSignup(BaseModel):
    username: str
    name: str
    birthday: Optional[date] = None
    email: EmailStr
    phone: Optional[str] = None
    password: str
    
class UserLogin(BaseModel):
    username: str
    password: str

class PromptRequest:
    prompt: str

# ========================================
# CORE ENDPOINTS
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
    
@app.post("/signup")
async def signup_user(user: UserSignup):
    with Session(engine) as session:
        # Check if username exists
        existing_user = session.exec(
            select(users_table).where(users_table.username == user.username)
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Username already taken"
            )
                # Create user
        hashed_password = pwd_context.hash(user.password)
        db_user = users_table(
            username=user.username,
            password_hash=hashed_password,
            name=user.name,
            email=user.email,
            phone=user.phone,
            birth_day=user.birthday,
        )

        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        return {"message": "User registered successfully", "user_id": db_user.id}
    
    
@app.post("/login")
async def login_user(user: UserLogin):
    with Session(engine) as session:
        db_user = session.exec(
            select(users_table).where(users_table.username == user.username)
        ).first()

        if not db_user:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )
        if not pwd_context.verify(user.password, db_user.password_hash):
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        return {"message": "Login successful", "user_id": db_user.id}

@app.post("/submit-mission")
async def create_user_mission(user_mission: user_mission_model):
    user_id = get_user_id_from_username(user_mission.username)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with username '{user_mission.username}' not found."
        )

    bmi = None
    if user_mission.weight and user_mission.height and user_mission.height > 0:
        height_m = user_mission.height / 100
        bmi = round(user_mission.weight / (height_m ** 2), 2)
    else:
         logger.warning("Could not calculate BMI due to missing or invalid height/weight.")

    mission_context = await get_mission_context_from_desc(user_id=user_id, description=user_mission.description,
                                                          bmi=bmi, allergens=user_mission.allergens, 
                                                          duration=user_mission.duration,
                                                          category=user_mission.category)
    
    new_description = mission_context
    logger.info(f"Calculated mission context: {mission_context}")
    
    # 3. Create database object
    db_mission = user_mission_table(
        user_id=user_id,
        mission_name=user_mission.mission_name,
        category=user_mission.category,
        height=user_mission.height,
        weight=user_mission.weight,
        bmi=bmi,
        description=new_description,
        allergens=user_mission.allergens,
        duration=user_mission.duration,
        date=datetime.utcnow()
    )

    # 4. Save to database
    saved_successfully, mission_id = save_to_mysql(db_mission)
    
    if saved_successfully:
        logger.info(f"User mission for user '{user_mission.username}' saved successfully! Mission ID: {mission_id}")
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"message": "Mission registered successfully.", "mission_id": mission_id}
        )
    else:
        logger.error(f"Failed to save user mission for user '{user_mission.username}'.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sorry, could not register your mission. Please try again later."
        )
        

@app.get("/missions/{username}")
async def get_mission(username: str):
    """
    Retrieve all missions for a given username.
    """
    user_id = get_user_id_from_username(username)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with username '{username}' not found."
        )

    with Session(engine) as session:
        missions = session.exec(
            select(user_mission_table).where(user_mission_table.user_id == user_id)
        ).all()

        return [mission.dict() for mission in missions]


@app.delete("/missions/{id}")
async def delete_mission(id: int):
    """
    Delete a mission by its ID.
    """
    with Session(engine) as session:
        mission = session.get(user_mission_table, id)
        if not mission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Mission with ID {id} not found."
            )
        session.delete(mission)
        session.commit()
        return {"message": f"Mission {id} deleted successfully"}


@app.put("/missions/{id}")
async def edit_mission(
    id: int,
    updated_data: dict = Body(...)
):
    """
    Update mission details by ID.
    Accepts partial updates.
    """
    with Session(engine) as session:
        mission = session.get(user_mission_table, id)
        if not mission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Mission with ID {id} not found."
            )

        # Update fields dynamically
        for key, value in updated_data.items():
            if hasattr(mission, key):
                setattr(mission, key, value)

        session.add(mission)
        session.commit()
        session.refresh(mission)

        return {"message": f"Mission {id} updated successfully", "mission": mission.dict()}


@app.get("/profile/{username}")
async def get_profile(username: str):
    """
    Retrieve all missions for a given username.
    """
    user_id = get_user_id_from_username(username)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with username '{username}' not found."
        )

    with Session(engine) as session:
        profile = session.exec(
            select(users_table).where(users_table.id == user_id)
        ).first()

        profile_dict = profile.dict()
        logger.info(f" profile's dict: {profile_dict}")
        return profile_dict
    

@app.put("/profile/{username}")
async def edit_mission(
    username: str,
    updated_data: dict = Body(...)
):
    """
    Update mission details by ID.
    Accepts partial updates.
    """
    user_id = get_user_id_from_username(username)
    with Session(engine) as session:
        profile = session.get(user_mission_table, user_id)
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Profile with ID {user_id} not found."
            )

        # Update fields dynamically
        for key, value in updated_data.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

        session.add(profile)
        session.commit()
        session.refresh(profile)

        return {"message": f"Profile {username} of userId {user_id} updated successfully", "profile": profile.dict()}

@app.get("")
async def get_health_response(request: PromptRequest):
    logger.info(f"User asked: {request}")
    response = ask_health_graph(health_question=request)
    return response

# ========================================
# STARTUP EVENT
# ========================================
@app.on_event("startup")
async def startup_event():
    """Log service availability on startup"""
    logger.info("=== AfyaPilot Health Assistant Starting ===")
    logger.info("=== Startup Complete ===")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)

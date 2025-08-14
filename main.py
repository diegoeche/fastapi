from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr, ConfigDict
from dotenv import load_dotenv
import asyncpg
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import Column, Integer, String, select
from sqlalchemy.pool import NullPool
import asyncio

# Load environment variables
load_dotenv()

app = FastAPI()

# Build database URL from environment variables
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER", "user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_NAME = os.getenv("DB_NAME", "app")

DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Database setup with proper async configuration
# Use NullPool to avoid event loop cross-attachment issues in tests and sync adapters
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)
SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

# Dependency to get database session
async def get_db():
    async with SessionLocal() as session:
        yield session

# User model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)

# Pydantic models
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    
    # Pydantic v2 style configuration
    model_config = ConfigDict(from_attributes=True)

# Ensure we're using the same database URL for the health check
DATABASE_URL_FOR_HEALTH = f"postgres://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

@app.get("/health")
async def health_check():
    try:
        conn = await asyncpg.connect(DATABASE_URL_FOR_HEALTH)
        await conn.close()
        return {"status": "OK"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@app.post("/users", response_model=UserResponse)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if user already exists
        result = await db.execute(
            select(User).where(User.email == user.email)
        )
        existing_user = result.scalars().first()
        
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")
        
        # Create new user
        db_user = User(email=user.email, password_hash=user.password)  # In a real app, we'd hash the password
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        
        return UserResponse(id=db_user.id, email=db_user.email)
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users", response_model=list[UserResponse])
async def list_users(search: str = None, db: AsyncSession = Depends(get_db)):
    try:
        if search:
            result = await db.execute(
                select(User).where(User.email.ilike(f"%{search}%"))
            )
        else:
            result = await db.execute(select(User))
        
        users = result.scalars().all()
        return [UserResponse(id=user.id, email=user.email) for user in users]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
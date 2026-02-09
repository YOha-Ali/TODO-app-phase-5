from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlmodel import SQLModel

# Correctly import the engine and all models that need to be created
from backend.src.database import engine
from backend.src.api.v1.api import api_router
from backend.src.models.task import Task
from backend.src.models.user import User


# Lifespan context manager to handle startup events
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server starting up...")
    # This line creates all tables registered with SQLModel.metadata
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully.")
    yield
    print("Server shutting down...")


app = FastAPI(title="VOID-TASK API", lifespan=lifespan)

# CORS middleware to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API router
app.include_router(api_router, prefix="/api/v1")
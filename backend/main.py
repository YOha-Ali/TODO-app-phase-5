import os
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai  # Latest SDK
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CLIENT SETUP ---
# Version v1beta naye models ke tools ke liye best hai
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={'api_version': 'v1beta'}
)

# In-memory Database
tasks_db = [{"id": 1, "title": "Slay the Griffin", "status": "Open"}]

# --- TOOLS (Functions) ---
def add_task(title: str) -> str:
    """Adds a new task to the list."""
    new_id = max([t['id'] for t in tasks_db], default=0) + 1
    tasks_db.append({"id": new_id, "title": title, "status": "Open"})
    return f"System: Contract added with ID {new_id}."

def delete_task_by_id(task_id: int) -> str:
    """Deletes a task by ID."""
    global tasks_db
    initial_len = len(tasks_db)
    tasks_db = [t for t in tasks_db if t['id'] != task_id]
    if len(tasks_db) < initial_len:
        return f"System: Contract with ID {task_id} terminated."
    return f"System: ID {task_id} not found."

def update_task_status(task_id: int, new_status: str) -> str:
    """Updates task status."""
    for t in tasks_db:
        if t['id'] == task_id:
            t['status'] = new_status
            return f"System: Task {task_id} updated to {new_status}."
    return f"System: Task ID {task_id} not found."

def list_tasks() -> str:
    """Lists all tasks."""
    if not tasks_db: return "System: Board is empty."
    tasks_info = [f"ID {t['id']}: {t['title']} ({t['status']})" for t in tasks_db]
    return "System: Current Contracts: " + " | ".join(tasks_info)

# --- AGENT CONFIG ---
# Gemini 2.0 Flash stable hai aur fast hai
MODEL_ID = "gemini-2.5-flash" 
SYSTEM_INSTRUCTION = (
    "You are a helpful Witcher Assistant. You manage a bounty board. "
    "Always use the ID number for deleting or updating tasks."
)

class Query(BaseModel):
    prompt: str

@app.post("/chat")
async def ask_ai(query: Query):
    try:
        # Har request par naya chat create hoga (No History)
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=query.prompt,
            config={
                'tools': [add_task, delete_task_by_id, update_task_status, list_tasks],
                'system_instruction': SYSTEM_INSTRUCTION
            }
        )
        
        return {
            "response": response.text, 
            "tasks": tasks_db
        }
    except Exception as e:
        print(f"DEBUG ERROR: {e}")
        return {
            "response": f"Witcher AI Error: {str(e)}", 
            "tasks": tasks_db
        }
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from backend.src.database import get_session
from backend.src.models.task import Task, TaskCreate, TaskPublic, TaskUpdate
from backend.src.services.task_service import (
    create_task,
    get_tasks_by_user,
    get_task_by_id,
    update_task,
    delete_task,
)

router = APIRouter()

@router.post("", response_model=TaskPublic, status_code=status.HTTP_201_CREATED)
def create_task_endpoint(task_create: TaskCreate, session: Session = Depends(get_session)):
    return create_task(task_create=task_create, user_id=1, session=session)

@router.get("", response_model=List[TaskPublic])
def list_tasks_endpoint(session: Session = Depends(get_session)):
    return get_tasks_by_user(user_id=1, session=session)

@router.patch("/{task_id}", response_model=TaskPublic)
def update_task_endpoint(task_id: int, task_update: TaskUpdate, session: Session = Depends(get_session)):
    task = get_task_by_id(task_id=task_id, user_id=1, session=session)
    if not task:
        raise HTTPException(status_code=404, detail="Mission not found in the void")
    return update_task(task=task, task_update=task_update, session=session)

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_endpoint(task_id: int, session: Session = Depends(get_session)):
    task = get_task_by_id(task_id=task_id, user_id=1, session=session)
    if not task:
        raise HTTPException(status_code=404, detail="Mission already aborted or not found")
    delete_task(task=task, session=session)
    return None
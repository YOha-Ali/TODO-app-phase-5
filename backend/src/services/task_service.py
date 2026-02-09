from sqlmodel import Session, select
from backend.src.models.task import Task, TaskCreate, TaskUpdate

def create_task(task_create: TaskCreate, user_id: int, session: Session):
    db_task = Task.model_validate(task_create, update={"user_id": user_id})
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

def get_tasks_by_user(user_id: int, session: Session):
    return session.exec(select(Task).where(Task.user_id == user_id)).all()

def get_task_by_id(task_id: int, user_id: int, session: Session):
    return session.exec(select(Task).where(Task.id == task_id, Task.user_id == user_id)).first()

def update_task(task: Task, task_update: TaskUpdate, session: Session):
    task_data = task_update.model_dump(exclude_unset=True)
    for key, value in task_data.items():
        setattr(task, key, value)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

def delete_task(task: Task, session: Session):
    session.delete(task)
    session.commit()
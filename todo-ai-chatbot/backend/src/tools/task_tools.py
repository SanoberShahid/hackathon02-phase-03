from sqlmodel import Session, select
from typing import List, Optional
from src.models.task_model import Task, TaskCreate, TaskUpdate, TaskPublic
from src.config.database import get_session
from contextlib import contextmanager


@contextmanager
def get_db_session():
    """Context manager for database sessions"""
    session = next(get_session())
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def add_task(user_id: str, title: str, description: Optional[str] = None) -> TaskPublic:
    """
    Add a new task to the user's task list.
    
    Args:
        user_id: The ID of the user who owns the task
        title: The title of the task
        description: An optional description of the task
    
    Returns:
        The created task object
    """
    with get_db_session() as session:
        task = Task(
            user_id=user_id,
            title=title,
            description=description,
            completed=False
        )
        session.add(task)
        session.commit()
        session.refresh(task)
        
        return TaskPublic.from_orm(task) if hasattr(TaskPublic, 'from_orm') else TaskPublic(**task.dict())


def list_tasks(user_id: str, status: str = "all") -> List[TaskPublic]:
    """
    List tasks for a user based on status.
    
    Args:
        user_id: The ID of the user whose tasks to list
        status: Filter by status - "all", "pending", or "completed"
    
    Returns:
        A list of task objects
    """
    with get_db_session() as session:
        query = select(Task).where(Task.user_id == user_id)
        
        if status == "pending":
            query = query.where(Task.completed == False)
        elif status == "completed":
            query = query.where(Task.completed == True)
        
        tasks = session.exec(query).all()
        
        return [TaskPublic.from_orm(task) if hasattr(TaskPublic, 'from_orm') else TaskPublic(**task.dict()) for task in tasks]


def complete_task(user_id: str, task_id: int) -> Optional[TaskPublic]:
    """
    Mark a task as complete.
    
    Args:
        user_id: The ID of the user who owns the task
        task_id: The ID of the task to mark as complete
    
    Returns:
        The updated task object, or None if task not found
    """
    with get_db_session() as session:
        task = session.get(Task, task_id)
        
        if task is None or task.user_id != user_id:
            return None
            
        task.completed = True
        session.add(task)
        session.commit()
        session.refresh(task)
        
        return TaskPublic.from_orm(task) if hasattr(TaskPublic, 'from_orm') else TaskPublic(**task.dict())


def delete_task(user_id: str, task_id: int) -> bool:
    """
    Delete a task.
    
    Args:
        user_id: The ID of the user who owns the task
        task_id: The ID of the task to delete
    
    Returns:
        True if the task was deleted, False otherwise
    """
    with get_db_session() as session:
        task = session.get(Task, task_id)
        
        if task is None or task.user_id != user_id:
            return False
            
        session.delete(task)
        session.commit()
        
        return True


def update_task(user_id: str, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Optional[TaskPublic]:
    """
    Update a task's title or description.
    
    Args:
        user_id: The ID of the user who owns the task
        task_id: The ID of the task to update
        title: New title (optional)
        description: New description (optional)
    
    Returns:
        The updated task object, or None if task not found
    """
    with get_db_session() as session:
        task = session.get(Task, task_id)
        
        if task is None or task.user_id != user_id:
            return None
            
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
            
        task.updated_at = task.__class__.updated_at.default.arg()
        session.add(task)
        session.commit()
        session.refresh(task)
        
        return TaskPublic.from_orm(task) if hasattr(TaskPublic, 'from_orm') else TaskPublic(**task.dict())
from sqlmodel import create_engine, Session
from typing import Generator
from dotenv import load_dotenv
import os

# Load environment variables from backend directory
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

# Database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Default to SQLite in backend directory
    DATABASE_URL = f"sqlite:///{os.path.join(backend_dir, 'todo_chatbot.db')}"

# Create engine
engine = create_engine(DATABASE_URL, echo=True)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def on_startup():
    """Initialize the database on startup"""
    from sqlmodel import SQLModel
    from src.models.task_model import Task
    from src.models.conversation_model import Conversation
    from src.models.message_model import Message

    # Create tables
    SQLModel.metadata.create_all(engine)
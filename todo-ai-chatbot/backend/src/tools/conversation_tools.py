from sqlmodel import Session, select
from typing import List, Optional
from src.models.conversation_model import Conversation, ConversationCreate, ConversationPublic
from src.models.message_model import Message, MessageCreate, MessagePublic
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


def create_conversation(user_id: str) -> ConversationPublic:
    """
    Create a new conversation for a user.
    
    Args:
        user_id: The ID of the user who owns the conversation
    
    Returns:
        The created conversation object
    """
    with get_db_session() as session:
        conversation = Conversation(
            user_id=user_id
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        
        return ConversationPublic.from_orm(conversation) if hasattr(ConversationPublic, 'from_orm') else ConversationPublic(**conversation.dict())


def get_or_create_conversation(user_id: str, conversation_id: Optional[int] = None) -> ConversationPublic:
    """
    Get an existing conversation or create a new one if it doesn't exist.
    
    Args:
        user_id: The ID of the user who owns the conversation
        conversation_id: The ID of the conversation to get (optional)
    
    Returns:
        The conversation object
    """
    with get_db_session() as session:
        if conversation_id:
            conversation = session.get(Conversation, conversation_id)
            if conversation and conversation.user_id == user_id:
                return ConversationPublic.from_orm(conversation) if hasattr(ConversationPublic, 'from_orm') else ConversationPublic(**conversation.dict())
        
        # Create a new conversation
        conversation = Conversation(user_id=user_id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        
        return ConversationPublic.from_orm(conversation) if hasattr(ConversationPublic, 'from_orm') else ConversationPublic(**conversation.dict())


def add_message_to_conversation(conversation_id: int, user_id: str, role: str, content: str) -> MessagePublic:
    """
    Add a message to a conversation.
    
    Args:
        conversation_id: The ID of the conversation
        user_id: The ID of the user who sent the message
        role: The role of the sender ("user" or "assistant")
        content: The content of the message
    
    Returns:
        The created message object
    """
    with get_db_session() as session:
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content
        )
        session.add(message)
        session.commit()
        session.refresh(message)
        
        return MessagePublic.from_orm(message) if hasattr(MessagePublic, 'from_orm') else MessagePublic(**message.dict())


def get_conversation_messages(conversation_id: int) -> List[MessagePublic]:
    """
    Get all messages in a conversation.
    
    Args:
        conversation_id: The ID of the conversation
    
    Returns:
        A list of message objects
    """
    with get_db_session() as session:
        messages = session.exec(
            select(Message).where(Message.conversation_id == conversation_id)
        ).all()
        
        return [MessagePublic.from_orm(msg) if hasattr(MessagePublic, 'from_orm') else MessagePublic(**msg.dict()) for msg in messages]
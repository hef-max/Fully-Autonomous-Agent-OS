"""
Database Models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Conversation(Base):
    """Conversation history"""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), index=True, nullable=False)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationship
    actions = relationship("Action", back_populates="conversation")


class Action(Base):
    """Action execution history"""
    __tablename__ = "actions"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=True)
    session_id = Column(String(100), index=True, nullable=False)
    action_type = Column(String(50), nullable=False)
    params = Column(JSON, nullable=True)
    result = Column(JSON, nullable=True)
    success = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationship
    conversation = relationship("Conversation", back_populates="actions")


class AgentState(Base):
    """Agent persistent state"""
    __tablename__ = "agent_states"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), unique=True, index=True, nullable=False)
    current_directory = Column(String(500), nullable=True)
    variables = Column(JSON, default={})
    browser_active = Column(Boolean, default=False)
    last_activity = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Memory(Base):
    """Long-term memory storage"""
    __tablename__ = "memories"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), index=True, nullable=False)
    key = Column(String(200), index=True, nullable=False)
    value = Column(Text, nullable=False)
    memory_type = Column(String(50), default="fact")  # fact, preference, context
    importance = Column(Integer, default=5)  # 1-10
    created_at = Column(DateTime, default=datetime.utcnow)
    accessed_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    access_count = Column(Integer, default=0)

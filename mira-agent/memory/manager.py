"""
Memory Management
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc

from memory.models import Conversation, Action, AgentState, Memory
from memory.database import db_manager


class MemoryManager:
    """Manages agent memory with PostgreSQL"""
    
    def __init__(self, session_id: str = "default"):
        self.session_id = session_id
    
    # ==================
    # CONVERSATION
    # ==================
    def add_conversation(self, role: str, content: str) -> int:
        """Add conversation message"""
        with db_manager.get_session() as session:
            conv = Conversation(
                session_id=self.session_id,
                role=role,
                content=content,
                timestamp=datetime.utcnow()
            )
            session.add(conv)
            session.flush()
            return conv.id
    
    def get_recent_conversations(self, limit: int = 20) -> List[Dict]:
        """Get recent conversations"""
        with db_manager.get_session() as session:
            conversations = session.query(Conversation).filter(
                Conversation.session_id == self.session_id
            ).order_by(
                desc(Conversation.timestamp)
            ).limit(limit).all()
            
            return [
                {
                    "role": conv.role,
                    "content": conv.content,
                    "timestamp": conv.timestamp.isoformat()
                }
                for conv in reversed(conversations)
            ]
    
    # ==================
    # ACTIONS
    # ==================
    def add_action(self, action_type: str, params: Dict, result: Any, success: bool = True) -> int:
        """Log action execution"""
        with db_manager.get_session() as session:
            action = Action(
                session_id=self.session_id,
                action_type=action_type,
                params=params,
                result=result if isinstance(result, dict) else {"output": str(result)},
                success=success,
                error_message=result.get("error") if isinstance(result, dict) and not success else None,
                timestamp=datetime.utcnow()
            )
            session.add(action)
            session.flush()
            return action.id
    
    def get_recent_actions(self, limit: int = 50) -> List[Dict]:
        """Get recent actions"""
        with db_manager.get_session() as session:
            actions = session.query(Action).filter(
                Action.session_id == self.session_id
            ).order_by(
                desc(Action.timestamp)
            ).limit(limit).all()
            
            return [
                {
                    "type": action.action_type,
                    "params": action.params,
                    "success": action.success,
                    "timestamp": action.timestamp.isoformat()
                }
                for action in reversed(actions)
            ]
    
    # ==================
    # AGENT STATE
    # ==================
    def get_state(self) -> Optional[AgentState]:
        """Get current agent state"""
        with db_manager.get_session() as session:
            return session.query(AgentState).filter(
                AgentState.session_id == self.session_id
            ).first()
    
    def update_state(self, **kwargs):
        """Update agent state"""
        with db_manager.get_session() as session:
            state = session.query(AgentState).filter(
                AgentState.session_id == self.session_id
            ).first()
            
            if not state:
                state = AgentState(session_id=self.session_id)
                session.add(state)
            
            for key, value in kwargs.items():
                if hasattr(state, key):
                    setattr(state, key, value)
            
            state.last_activity = datetime.utcnow()
    
    # ==================
    # LONG-TERM MEMORY
    # ==================
    def store_memory(self, key: str, value: str, memory_type: str = "fact", importance: int = 5):
        """Store long-term memory"""
        with db_manager.get_session() as session:
            memory = Memory(
                session_id=self.session_id,
                key=key,
                value=value,
                memory_type=memory_type,
                importance=importance,
                created_at=datetime.utcnow(),
                accessed_at=datetime.utcnow(),
                access_count=0
            )
            session.add(memory)
    
    def recall_memory(self, key: str) -> Optional[str]:
        """Recall memory by key"""
        with db_manager.get_session() as session:
            memory = session.query(Memory).filter(
                Memory.session_id == self.session_id,
                Memory.key == key
            ).first()
            
            if memory:
                # Update access tracking
                memory.accessed_at = datetime.utcnow()
                memory.access_count += 1
                return memory.value
            
            return None
    
    def search_memories(self, query: str, limit: int = 10) -> List[Dict]:
        """Search memories (simple text search)"""
        with db_manager.get_session() as session:
            memories = session.query(Memory).filter(
                Memory.session_id == self.session_id,
                Memory.value.ilike(f"%{query}%")
            ).order_by(
                desc(Memory.importance),
                desc(Memory.accessed_at)
            ).limit(limit).all()
            
            return [
                {
                    "key": mem.key,
                    "value": mem.value,
                    "type": mem.memory_type,
                    "importance": mem.importance
                }
                for mem in memories
            ]
    
    # ==================
    # CONTEXT
    # ==================
    def get_context(self) -> str:
        """Get context summary for LLM"""
        context = []
        
        # Recent conversations
        recent_convs = self.get_recent_conversations(limit=5)
        if recent_convs:
            context.append("Recent conversation:")
            for conv in recent_convs:
                context.append(f"- {conv['role']}: {conv['content'][:100]}")
        
        # Recent actions
        recent_actions = self.get_recent_actions(limit=5)
        if recent_actions:
            context.append("\nRecent actions:")
            for action in recent_actions:
                status = "✓" if action["success"] else "✗"
                context.append(f"- {status} {action['type']}")
        
        # Agent state
        state = self.get_state()
        if state:
            context.append(f"\nCurrent directory: {state.current_directory}")
            if state.variables:
                context.append(f"Variables: {list(state.variables.keys())}")
        
        return "\n".join(context)
    
    # ==================
    # CLEANUP
    # ==================
    def cleanup_old_data(self, days: int = 30):
        """Clean up old data"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        with db_manager.get_session() as session:
            # Delete old conversations
            deleted_convs = session.query(Conversation).filter(
                Conversation.session_id == self.session_id,
                Conversation.timestamp < cutoff_date
            ).delete()
            
            # Delete old actions
            deleted_actions = session.query(Action).filter(
                Action.session_id == self.session_id,
                Action.timestamp < cutoff_date
            ).delete()
            
            print(f"🗑️ Cleaned up {deleted_convs} conversations, {deleted_actions} actions")

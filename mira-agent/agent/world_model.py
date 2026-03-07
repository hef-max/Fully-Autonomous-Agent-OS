"""
World Model (WM) - System 2
Models environment state, user, and tasks

Components:
- Environment State: System context, available tools
- User Model: Preferences, patterns, history
- Task State: Current goals, progress

Works with CBE to make informed decisions
"""
from typing import Dict, List, Optional
import json
from datetime import datetime
from agent.universal_observer import UniversalObserver


class UserModel:
    """Model of user preferences and patterns"""
    def __init__(self):
        self.preferences = {}
        self.interaction_history = []
        self.patterns = {}
        self.last_seen = None
    
    def update_from_interaction(self, user_input: str, agent_response: str, feedback: Optional[str] = None):
        """Learn from interaction"""
        self.interaction_history.append({
            "input": user_input,
            "response": agent_response,
            "feedback": feedback,
            "timestamp": datetime.now().isoformat()
        })
        self.last_seen = datetime.now()
        
        # Keep last 50 interactions
        if len(self.interaction_history) > 50:
            self.interaction_history.pop(0)
    
    def infer_preference(self, key: str, value: any):
        """Infer user preference"""
        if key not in self.preferences:
            self.preferences[key] = {"value": value, "confidence": 0.5, "count": 1}
        else:
            self.preferences[key]["count"] += 1
            self.preferences[key]["confidence"] = min(0.95, self.preferences[key]["confidence"] + 0.1)
    
    def get_summary(self) -> Dict:
        """User model summary"""
        return {
            "interactions": len(self.interaction_history),
            "preferences": len(self.preferences),
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        }


class TaskState:
    """Current task/goal tracking"""
    def __init__(self):
        self.current_goal = None
        self.sub_goals = []
        self.completed_steps = []
        self.context = {}
    
    def set_goal(self, goal: str):
        """Set new goal"""
        self.current_goal = goal
        self.sub_goals = []
        self.completed_steps = []
    
    def add_sub_goal(self, sub_goal: str):
        """Add sub-goal"""
        self.sub_goals.append({"goal": sub_goal, "status": "pending"})
    
    def complete_step(self, step: str):
        """Mark step complete"""
        self.completed_steps.append({"step": step, "when": datetime.now().isoformat()})
    
    def get_progress(self) -> Dict:
        """Task progress"""
        return {
            "goal": self.current_goal,
            "sub_goals": len(self.sub_goals),
            "completed": len(self.completed_steps),
            "active": self.current_goal is not None
        }


class WorldModel:
    """
    World Model: Understanding of environment, user, and tasks
    Provides context for decision-making
    """
    
    def __init__(self):
        # Environment
        self.observer = UniversalObserver()
        self.environment_state = {}
        
        # User
        self.user = UserModel()
        
        # Task
        self.task = TaskState()
        
        # Available tools/skills
        self.available_tools = [
            "file_ops", "browser", "code_execution", 
            "vision", "system_monitor"
        ]
        
        print("✅ World Model initialized")
    
    def update(self):
        """Update world model with current state"""
        # Update environment state
        self.observer.collect_context()
        self.environment_state = {
            "system_health": self._assess_system_health(),
            "resources": self._get_resource_state(),
            "context_timestamp": datetime.now().isoformat()
        }
    
    def _assess_system_health(self) -> str:
        """Quick system health assessment"""
        ctx = self.observer.context
        
        cpu = ctx.get('cpu', {}).get('usage_percent', 0)
        mem = ctx.get('memory', {}).get('percent', 0)
        
        if cpu > 85 or mem > 90:
            return "stressed"
        elif cpu > 60 or mem > 75:
            return "busy"
        else:
            return "healthy"
    
    def _get_resource_state(self) -> Dict:
        """Current resource availability"""
        ctx = self.observer.context
        
        return {
            "cpu_available": 100 - ctx.get('cpu', {}).get('usage_percent', 0),
            "memory_available": ctx.get('memory', {}).get('available_gb', 0),
            "battery_percent": ctx.get('battery', {}).get('percent') if ctx.get('battery') else None,
        }
    
    def get_context_for_decision(self) -> Dict:
        """
        Get comprehensive context for decision-making
        Used by CBE to make informed choices
        """
        self.update()
        
        return {
            "environment": {
                "health": self.environment_state.get("system_health"),
                "resources": self.environment_state.get("resources"),
                "context_summary": self.observer.get_context_summary(),
            },
            "user": {
                "preferences": self.user.preferences,
                "recent_interactions": len(self.user.interaction_history),
            },
            "task": {
                "current_goal": self.task.current_goal,
                "progress": self.task.get_progress(),
            },
            "capabilities": {
                "available_tools": self.available_tools,
                "llm_available": True,  # Would check actual LLM status
            }
        }
    
    def record_interaction(self, user_input: str, agent_response: str, feedback: Optional[str] = None):
        """Record interaction for user modeling"""
        self.user.update_from_interaction(user_input, agent_response, feedback)
    
    def start_task(self, goal: str):
        """Start new task"""
        self.task.set_goal(goal)
        print(f"📋 Task started: {goal}")
    
    def update_task_progress(self, step: str):
        """Update task progress"""
        self.task.complete_step(step)
        print(f"   ✓ Completed: {step}")
    
    def get_summary(self) -> Dict:
        """World model summary"""
        self.update()
        
        return {
            "environment": {
                "health": self.environment_state.get("system_health"),
                "cpu": self.observer.context.get('cpu', {}).get('usage_percent', 0),
                "memory": self.observer.context.get('memory', {}).get('percent', 0),
            },
            "user": self.user.get_summary(),
            "task": self.task.get_progress(),
            "tools": len(self.available_tools),
        }
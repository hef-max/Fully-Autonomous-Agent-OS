"""
Vision Agents Integration for Mira
Uses Vision Agents + Gemini 2.5 for precise computer control
NO TTS/STT - Pure CLI with vision capability
"""
import os
import time
from typing import Dict, Optional
from pathlib import Path

# Check if vision_agents is available
try:
    from vision_agents import Agent
    from vision_agents.tools import tool
    VISION_AGENTS_AVAILABLE = True
except ImportError:
    VISION_AGENTS_AVAILABLE = False
    print("⚠️ Vision Agents not installed. Install: pip install vision-agents")

import pyautogui
from config import settings


class VisionAgent:
    """
    Vision-powered agent using Vision Agents framework
    Provides precise coordinate detection and action execution
    """
    
    def __init__(self):
        self.agent = None
        self.enabled = False
        
        if not VISION_AGENTS_AVAILABLE:
            print("⚠️ Vision Agents framework not available")
            return
        
        # Check Gemini API key
        if not settings.GEMINI_API_KEY:
            print("⚠️ Gemini API key not set")
            return
        
        try:
            # Set environment variable for vision_agents
            os.environ["GEMINI_API_KEY"] = settings.GEMINI_API_KEY
            
            # Initialize agent with Gemini 2.5 Flash
            self.agent = Agent(
                model="gemini-2.5-flash",  # Use latest available
                tools=self._create_tools(),
                vision_config={
                    "mode": "screenshot",  # Not live stream for CLI
                    "coordinate_detection": True
                }
            )
            
            self.enabled = True
            print("✅ Vision Agent initialized (Gemini 2.5)")
            
        except Exception as e:
            print(f"⚠️ Vision Agent init failed: {e}")
            self.enabled = False
    
    def _create_tools(self):
        """Create action tools for the agent"""
        
        @tool
        def click(x: int, y: int):
            """Click at screen coordinates"""
            pyautogui.click(x, y)
            time.sleep(0.5)
            return f"Clicked at ({x}, {y})"
        
        @tool
        def type_text(text: str):
            """Type text naturally"""
            for char in text:
                pyautogui.write(char)
                time.sleep(0.05)
            return f"Typed: {text}"
        
        @tool
        def scroll(direction: str = "down", amount: int = 3):
            """Scroll screen"""
            scroll_amount = -amount if direction == "down" else amount
            pyautogui.scroll(scroll_amount)
            return f"Scrolled {direction}"
        
        @tool
        def press_key(key: str):
            """Press keyboard key"""
            pyautogui.press(key)
            return f"Pressed {key}"
        
        @tool
        def get_mouse_position():
            """Get current mouse position"""
            pos = pyautogui.position()
            return f"Mouse at ({pos.x}, {pos.y})"
        
        return [click, type_text, scroll, press_key, get_mouse_position]
    
    def execute_goal(self, goal: str, max_steps: int = 15) -> Dict:
        """
        Execute a goal using vision
        
        Args:
            goal: Natural language goal (e.g., "Click the send button")
            max_steps: Maximum steps to try
            
        Returns:
            Dict with success, message, steps taken
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "Vision Agent not available"
            }
        
        try:
            print(f"\n🎯 Vision Agent Goal: {goal}")
            print("   Vision Agent analyzing screen...")
            
            # Execute with vision agents
            result = self.agent.execute(
                goal=goal,
                max_steps=max_steps,
                verbose=False  # We'll show our own messages
            )
            
            return {
                "success": True,
                "message": f"Goal executed: {goal}",
                "result": result
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def find_element(self, description: str) -> Dict:
        """
        Find element on screen and return coordinates
        
        Args:
            description: Element description (e.g., "send button", "search box")
            
        Returns:
            Dict with x, y coordinates or error
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "Vision Agent not available"
            }
        
        try:
            # Take screenshot
            screenshot = pyautogui.screenshot()
            
            # Ask vision model to find element
            prompt = f"Find the {description} on this screen. Return ONLY the coordinates in format: x=NUMBER, y=NUMBER"
            
            # Use vision agent to analyze
            # This is simplified - actual implementation would use agent's vision
            print(f"   🔍 Looking for: {description}")
            
            # For now, return placeholder
            # Actual implementation would parse agent's response
            return {
                "success": False,
                "error": "Element finding not fully implemented yet"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Global instance
vision_agent = VisionAgent()


# === Easy-to-use functions ===

def vision_execute(goal: str) -> Dict:
    """
    Execute goal with vision agent
    
    Example:
        vision_execute("Click the post button")
        vision_execute("Type 'Hello World' in the text box")
        vision_execute("Scroll down to see more posts")
    """
    return vision_agent.execute_goal(goal)


def vision_click(element: str) -> Dict:
    """
    Find and click element using vision
    
    Example:
        vision_click("send button")
        vision_click("profile picture")
    """
    goal = f"Find and click the {element}"
    return vision_agent.execute_goal(goal)


def vision_type(element: str, text: str) -> Dict:
    """
    Find element and type text
    
    Example:
        vision_type("search box", "artificial intelligence")
        vision_type("status input", "Hello World!")
    """
    goal = f"Find the {element}, click it, and type '{text}'"
    return vision_agent.execute_goal(goal)


def vision_enabled() -> bool:
    """Check if vision agent is available"""
    return vision_agent.enabled


# === Fallback to simple vision (if Vision Agents not available) ===

def simple_vision_click(description: str) -> Dict:
    """
    Fallback: Use our existing vision + pyautogui
    When Vision Agents not available
    """
    try:
        from agent.vision import mira_look
        import pyautogui
        
        # Take screenshot and ask vision
        question = f"Where is the {description}? Give approximate x,y coordinates."
        
        result = mira_look(question)
        
        if not result.get("success"):
            return result
        
        answer = result.get("answer", "")
        
        # Parse coordinates (simplified)
        import re
        match = re.search(r'x[:\s]*(\d+).*?y[:\s]*(\d+)', answer, re.IGNORECASE)
        
        if match:
            x = int(match.group(1))
            y = int(match.group(2))
            
            print(f"   Found at ({x}, {y})")
            pyautogui.click(x, y)
            
            return {
                "success": True,
                "message": f"Clicked {description} at ({x}, {y})"
            }
        else:
            return {
                "success": False,
                "error": "Could not parse coordinates",
                "vision_answer": answer
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
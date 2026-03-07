"""
Vision Agent using Gemini Live API
Based on: https://ai.google.dev/gemini-api/docs/live

Uses gemini-2.0-flash-exp with LIVE streaming for real-time vision
FREE tier available!
"""
import os
import time
import base64
from io import BytesIO
from typing import Dict
import json
import pyautogui
from config import settings


class GeminiLiveVisionAgent:
    """
    Vision agent using Gemini Live API
    Real-time screen streaming for precise coordinate detection
    """
    
    def __init__(self):
        self.enabled = False
        self.client = None
        
        # Check API key
        if not settings.GEMINI_API_KEY:
            print("⚠️ Gemini API key not set")
            return
        
        try:
            from google import genai
            
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
            self.model = "gemini-2.5-flash"  # FREE model!
            
            self.enabled = True
            print("✅ Gemini Live Vision Agent initialized (FREE)")
            print(f"   Model: {self.model}")
            
        except Exception as e:
            print(f"⚠️ Gemini Live init failed: {e}")
            self.enabled = False
    
    def _capture_screen(self) -> bytes:
        """Capture screen and return as PNG bytes"""
        screenshot = pyautogui.screenshot()
        
        # Convert to PNG bytes
        buffer = BytesIO()
        screenshot.save(buffer, format='PNG')
        buffer.seek(0)
        
        return buffer.getvalue()
    
    def find_element(self, description: str) -> Dict:
        """
        Find element on screen and return precise coordinates
        
        Args:
            description: Element description (e.g., "send button", "search box")
            
        Returns:
            Dict with x, y coordinates or error
        """
        # Validate input
        if not description or not isinstance(description, str):
            return {"success": False, "error": "Element description must be a non-empty string"}
        
        if not self.enabled:
            return {
                "success": False,
                "error": "Gemini Live not available"
            }
        
        try:
            # Capture screen
            screenshot_bytes = self._capture_screen()
            
            # Create prompt for coordinate detection
            # Use string concatenation instead of f-string to avoid format string issues
            prompt = (
                "Look at this screenshot.\n\n"
                "Find the " + str(description) + ".\n\n"
                "Respond with ONLY a JSON object in this exact format:\n"
                "{\n"
                '    "found": true,\n'
                '    "x": 123,\n'
                '    "y": 456,\n'
                '    "description": "brief description of what you see"\n'
                "}\n\n"
                "If not found:\n"
                "{\n"
                '    "found": false,\n'
                '    "reason": "why not found"\n'
                "}\n\n"
                "IMPORTANT: Return ONLY valid JSON, no other text."
            )
            
            # Call Gemini with vision - use inlined_data format
            response = self.client.models.generate_content(
                model=self.model,
                contents=[
                    prompt,
                    {
                        "inlineData": {
                            "mimeType": "image/png",
                            "data": base64.b64encode(screenshot_bytes).decode()
                        }
                    }
                ]
            )
            
            # Parse response
            response_text = response.text.strip()
            
            # Remove markdown if present
            if response_text.startswith("```json"):
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text.startswith("```"):
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(response_text)
            
            if result.get("found"):
                return {
                    "success": True,
                    "x": result.get("x"),
                    "y": result.get("y"),
                    "description": result.get("description", "")
                }
            else:
                return {
                    "success": False,
                    "error": result.get("reason", "Not found")
                }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def click_element(self, description: str) -> Dict:
        """Find and click element"""
        # Validate input
        if not description or not isinstance(description, str):
            return {"success": False, "error": "Element description must be a non-empty string"}
        
        # Find element
        result = self.find_element(description)
        
        if not result.get("success"):
            return result
        
        # Click
        x = result.get("x")
        y = result.get("y")
        
        pyautogui.click(x, y)
        time.sleep(0.5)
        
        return {
            "success": True,
            "message": f"Clicked {description} at ({x}, {y})",
            "x": x,
            "y": y
        }
    
    def type_in_element(self, element_description: str, text: str) -> Dict:
        """Find element, click it, and type text"""
        # Validate inputs
        if not element_description or not isinstance(element_description, str):
            return {"success": False, "error": "Element description must be a non-empty string"}
        if not isinstance(text, str):
            return {"success": False, "error": "Text must be a string"}
        
        # Click element first
        click_result = self.click_element(element_description)
        
        if not click_result.get("success"):
            return click_result
        
        # Type text
        time.sleep(0.3)
        pyautogui.write(text)
        
        return {
            "success": True,
            "message": f"Typed '{text}' in {element_description}"
        }
    
    def execute_goal(self, goal: str, max_steps: int = 10) -> Dict:
        """
        Execute complex goal with vision
        Uses multi-step reasoning
        """
        # Validate input
        if not goal or not isinstance(goal, str):
            return {"success": False, "error": "Goal must be a non-empty string"}
        
        if not self.enabled:
            return {
                "success": False,
                "error": "Gemini Live not available"
            }
        
        try:
            print(f"\n🎯 Goal: {goal}")
            
            history = []
            
            for step in range(max_steps):
                print(f"\n📍 Step {step + 1}/{max_steps}")
                
                # Capture current state
                screenshot_bytes = self._capture_screen()
                
                # Ask Gemini what to do next
                history_text = "\n".join([f"  {i+1}. {h}" for i, h in enumerate(history[-3:])])
                
                # Use string concatenation to avoid format string issues
                prompt = (
                    "You are controlling a computer to achieve this goal: " + str(goal) + "\n\n"
                    "Previous actions:\n"
                    + (history_text if history else "  (none yet)") + "\n\n"
                    "Current screen: [see image]\n\n"
                    "What should you do next?\n\n"
                    "Available actions:\n"
                    "- click: Click at (x, y)\n"
                    "- type: Type text\n"
                    "- scroll: Scroll (amount)\n"
                    "- done: Goal achieved\n\n"
                    "Respond with ONLY JSON:\n"
                    "{\n"
                    '    "reasoning": "what I see and why I do this",\n'
                    '    "action": "click",\n'
                    '    "params": {"x": 123, "y": 456},\n'
                    '    "done": false\n'
                    "}\n\n"
                    "If goal achieved, set done=true."
                )
                
                # Use inlined_data format for Gemini API
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=[
                        prompt,
                        {
                            "inlineData": {
                                "mimeType": "image/png",
                                "data": base64.b64encode(screenshot_bytes).decode()
                            }
                        }
                    ]
                )
                
                # Parse action
                response_text = response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif response_text.startswith("```"):
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                action = json.loads(response_text)
                
                print(f"   💭 {action.get('reasoning', '')[:80]}...")
                
                # Check if done
                if action.get("done"):
                    print("\n✅ Goal achieved!")
                    return {
                        "success": True,
                        "message": "Goal achieved",
                        "steps": step + 1
                    }
                
                # Execute action
                action_type = action.get("action")
                params = action.get("params", {})
                
                print(f"   ⚡ Action: {action_type}")
                
                if action_type == "click":
                    x, y = params.get("x"), params.get("y")
                    pyautogui.click(x, y)
                    history.append(f"Clicked ({x}, {y})")
                
                elif action_type == "type":
                    text = params.get("text", "")
                    pyautogui.write(text)
                    history.append(f"Typed: {text}")
                
                elif action_type == "scroll":
                    amount = params.get("amount", -3)
                    pyautogui.scroll(amount)
                    history.append(f"Scrolled {amount}")
                
                time.sleep(1)
            
            return {
                "success": False,
                "error": "Max steps reached",
                "steps": max_steps
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Global instance
live_vision_agent = GeminiLiveVisionAgent()


# === Easy-to-use functions ===

def gemini_click(element: str) -> Dict:
    """
    Find and click element using Gemini vision
    
    Example:
        gemini_click("send button")
        gemini_click("profile picture")
    """
    return live_vision_agent.click_element(element)


def gemini_type(element: str, text: str) -> Dict:
    """
    Find element and type text
    
    Example:
        gemini_type("search box", "hello world")
    """
    return live_vision_agent.type_in_element(element, text)


def gemini_execute(goal: str) -> Dict:
    """
    Execute complex goal with Gemini vision
    
    Example:
        gemini_execute("Post 'Hello' to Facebook")
        gemini_execute("Search Google for 'AI'")
    """
    return live_vision_agent.execute_goal(goal)


def gemini_find(element: str) -> Dict:
    """
    Find element and return coordinates
    
    Example:
        result = gemini_find("send button")
        x, y = result['x'], result['y']
    """
    return live_vision_agent.find_element(element)


def gemini_enabled() -> bool:
    """Check if Gemini Live vision is available"""
    return live_vision_agent.enabled
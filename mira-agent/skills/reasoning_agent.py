"""
Reasoning Agent Prototype
True agent that reasons about screen, not executes functions

Architecture:
1. SEE (screenshot)
2. THINK (what to do next)
3. ACT (mouse/keyboard)
4. LOOP (until done)
"""
import pyautogui
import time
import base64
from io import BytesIO
from typing import Dict, List
import json
from config import settings


class ReasoningAgent:
    """
    Agent that reasons about screen in real-time
    Not function-based, but reasoning-based!
    """
    
    def __init__(self):
        self.history = []
        self.max_steps = 20  # Safety limit
        
        # Initialize VLM (Gemini 2.0 Flash - free!)
        try:
            from google import genai
            if settings.GEMINI_API_KEY:
                self.vlm = genai.Client(api_key=settings.GEMINI_API_KEY)
                print("✅ VLM (Gemini) ready")
            else:
                self.vlm = None
                print("⚠️ No Gemini API key")
        except Exception as e:
            self.vlm = None
            print(f"⚠️ VLM init failed: {e}")
        
        # Safety
        pyautogui.PAUSE = 0.5
        pyautogui.FAILSAFE = True
        
        print("🤖 Reasoning Agent initialized")
        print("   Move mouse to top-left to abort")
    
    def execute(self, goal: str, verbose: bool = True) -> Dict:
        """
        Execute goal through reasoning loop
        
        Example:
        agent.execute("Post 'Hello' to Facebook")
        
        Agent will:
        1. See current screen
        2. Decide what to do
        3. Do it
        4. Check if done
        5. Repeat until goal achieved
        """
        if verbose:
            print("\n" + "=" * 60)
            print(f"🎯 GOAL: {goal}")
            print("=" * 60)
        
        self.history = []
        
        for step in range(self.max_steps):
            if verbose:
                print(f"\n📍 Step {step + 1}/{self.max_steps}")
            
            try:
                # 1. OBSERVE current state
                screenshot = self._take_screenshot()
                
                # 2. REASON what to do next
                action = self._decide_next_action(
                    screenshot, 
                    goal, 
                    self.history,
                    verbose
                )
                
                if not action:
                    return {
                        "success": False,
                        "error": "Could not decide action",
                        "steps": step + 1
                    }
                
                # 3. CHECK if goal achieved
                if action.get("done"):
                    if verbose:
                        print("\n✅ Goal achieved!")
                    return {
                        "success": True,
                        "message": f"Goal achieved in {step + 1} steps",
                        "steps": step + 1,
                        "history": self.history
                    }
                
                # 4. ACT
                self._perform_action(action, verbose)
                
                # 5. WAIT for effect
                wait_time = action.get("wait", 1)
                time.sleep(wait_time)
                
                # 6. RECORD
                self.history.append(action)
                
            except KeyboardInterrupt:
                if verbose:
                    print("\n\n⚠️ Interrupted by user")
                return {
                    "success": False,
                    "error": "Interrupted",
                    "steps": step + 1,
                    "history": self.history
                }
            except Exception as e:
                if verbose:
                    print(f"\n❌ Error: {e}")
                return {
                    "success": False,
                    "error": str(e),
                    "steps": step + 1,
                    "history": self.history
                }
        
        # Max steps reached
        if verbose:
            print(f"\n⚠️ Max steps ({self.max_steps}) reached")
        
        return {
            "success": False,
            "error": "Max steps reached",
            "steps": self.max_steps,
            "history": self.history
        }
    
    def _take_screenshot(self) -> bytes:
        """Take screenshot and convert to bytes"""
        screenshot = pyautogui.screenshot()
        
        # Convert to bytes
        buffer = BytesIO()
        screenshot.save(buffer, format='PNG')
        buffer.seek(0)
        
        return buffer.getvalue()
    
    def _decide_next_action(self, screenshot: bytes, goal: str, history: List, verbose: bool) -> Dict:
        """
        Use VLM to decide next action
        This is the REASONING part!
        """
        if not self.vlm:
            print("❌ VLM not available")
            return None
        
        if verbose:
            print("   🧠 Thinking...")
        
        # Build context
        history_text = "\n".join([
            f"   {i+1}. {h.get('action_type')}: {h.get('reasoning', '')}"
            for i, h in enumerate(history[-5:])  # Last 5 steps
        ])
        
        prompt = f"""You are a computer-using agent. You can see the screen and control mouse/keyboard.

GOAL: {goal}

PREVIOUS ACTIONS:
{history_text if history else "   (none yet)"}

CURRENT SCREEN: [See image]

What should you do next to achieve the goal?

Available actions:
1. click: Click at position (x, y)
2. type: Type text
3. scroll: Scroll (amount: positive=up, negative=down)
4. press: Press key (enter, tab, etc)
5. wait: Wait N seconds
6. done: Goal achieved

Analyze the screen and decide your next action. Be specific about coordinates if clicking.

Respond ONLY in this JSON format:
{{
    "reasoning": "I see X on screen, so I should Y",
    "action_type": "click",
    "params": {{"x": 500, "y": 300}},
    "wait": 1,
    "confidence": 0.9,
    "done": false
}}

If goal is achieved, set "done": true and explain in reasoning.

IMPORTANT:
- Look at CURRENT screen state
- Be precise with coordinates
- Explain your reasoning
- Set done=true when goal is achieved
"""
        
        try:
            # Encode screenshot
            screenshot_b64 = base64.b64encode(screenshot).decode()
            
            # Call VLM
            response = self.vlm.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=[
                    prompt,
                    {
                        "mime_type": "image/png",
                        "data": screenshot_b64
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
            
            action = json.loads(response_text)
            
            if verbose:
                print(f"   💭 Reasoning: {action.get('reasoning', 'N/A')[:80]}...")
                print(f"   🎯 Action: {action.get('action_type')}")
                print(f"   📊 Confidence: {action.get('confidence', 0):.0%}")
            
            return action
            
        except Exception as e:
            if verbose:
                print(f"   ❌ Decision error: {e}")
            return None
    
    def _perform_action(self, action: Dict, verbose: bool):
        """Execute the decided action"""
        action_type = action.get("action_type")
        params = action.get("params", {})
        
        if verbose:
            print(f"   ⚡ Executing: {action_type}")
        
        if action_type == "click":
            x = params.get("x")
            y = params.get("y")
            if x and y:
                pyautogui.click(x, y)
                if verbose:
                    print(f"      Clicked ({x}, {y})")
        
        elif action_type == "type":
            text = params.get("text", "")
            if text:
                pyautogui.write(text)
                if verbose:
                    print(f"      Typed: {text[:30]}...")
        
        elif action_type == "scroll":
            amount = params.get("amount", -3)
            pyautogui.scroll(amount)
            if verbose:
                direction = "up" if amount > 0 else "down"
                print(f"      Scrolled {direction}")
        
        elif action_type == "press":
            key = params.get("key", "")
            if key:
                pyautogui.press(key)
                if verbose:
                    print(f"      Pressed {key}")
        
        elif action_type == "wait":
            seconds = params.get("seconds", 1)
            time.sleep(seconds)
            if verbose:
                print(f"      Waited {seconds}s")
        
        else:
            if verbose:
                print(f"      Unknown action: {action_type}")


# Global instance
reasoning_agent = ReasoningAgent()


# === Easy-to-use function ===

def execute_goal(goal: str, verbose: bool = True) -> Dict:
    """
    Execute a goal using reasoning agent
    
    Example:
    execute_goal("Post 'Hello' to Facebook")
    execute_goal("Search Google for 'cats'")
    execute_goal("Open Calculator")
    """
    return reasoning_agent.execute(goal, verbose)
"""
Natural Browser Automation
Combines Vision + PyAutoGUI for human-like interaction

Workflow:
1. Vision: See screen, find button
2. PyAutoGUI: Move mouse naturally, click
3. Type: Human-like typing speed
"""
import pyautogui
import time
import random
from typing import Dict, Optional, Tuple

class HumanMovement:
    """Human-like mouse and keyboard control"""
    
    def __init__(self):
        # Slower for more natural movement
        pyautogui.PAUSE = 0.5
        # Safety: Move to top-left corner to abort
        pyautogui.FAILSAFE = True
        
        print("🖱️ Human Movement initialized")
        print("   Safety: Move mouse to top-left corner to abort")
    
    def move_to(self, x: int, y: int, duration: Optional[float] = None) -> Dict:
        """Move mouse naturally to position"""
        try:
            if duration is None:
                # Random duration for natural feel
                duration = random.uniform(0.8, 1.5)
            
            print(f"🖱️ Moving to ({x}, {y})...")
            
            # Smooth easing movement (not straight line!)
            pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)
            
            return {
                "success": True,
                "message": f"Moved to ({x}, {y})",
                "position": (x, y)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def click_at(self, x: int, y: int) -> Dict:
        """Move and click at position"""
        try:
            # Move to position
            move_result = self.move_to(x, y)
            if not move_result.get("success"):
                return move_result
            
            # Small random delay before click (human-like)
            time.sleep(random.uniform(0.1, 0.3))
            
            print(f"   Clicking...")
            pyautogui.click()
            
            return {
                "success": True,
                "message": f"Clicked at ({x}, {y})"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def type_text(self, text: str, typing_speed: str = "normal") -> Dict:
        """Type text with human-like speed variations"""
        try:
            print(f"⌨️ Typing: {text[:30]}...")
            
            # Speed presets
            speeds = {
                "slow": (0.1, 0.3),
                "normal": (0.05, 0.15),
                "fast": (0.02, 0.08)
            }
            
            min_delay, max_delay = speeds.get(typing_speed, speeds["normal"])
            
            for char in text:
                pyautogui.write(char)
                # Random delay between characters (like real typing!)
                time.sleep(random.uniform(min_delay, max_delay))
            
            return {
                "success": True,
                "message": f"Typed {len(text)} characters"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def scroll(self, amount: int = -3) -> Dict:
        """Scroll (negative = down, positive = up)"""
        try:
            print(f"📜 Scrolling {'down' if amount < 0 else 'up'}...")
            pyautogui.scroll(amount)
            
            return {
                "success": True,
                "message": f"Scrolled {abs(amount)} clicks"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_screen_size(self) -> Tuple[int, int]:
        """Get screen dimensions"""
        return pyautogui.size()


# Global instance
motor = HumanMovement()


class VisionGuidedControl:
    """
    Combines Vision + PyAutoGUI
    Uses vision to find elements, PyAutoGUI to interact
    """
    
    def __init__(self):
        self.motor = motor
        
    def find_and_click(self, element_description: str) -> Dict:
        """
        Use vision to find element, then click it
        
        Example:
        find_and_click("button that says 'Post'")
        find_and_click("text input box for status")
        """
        try:
            from agent.vision import mira_look
            
            # 1. Take screenshot and analyze with vision
            print(f"👁️ Looking for: {element_description}")
            
            question = f"Find the {element_description}. What are the approximate coordinates (x, y) in pixels? Also describe its position."
            
            vision_result = mira_look(question)
            
            if not vision_result.get("success"):
                return vision_result
            
            answer = vision_result.get("answer", "")
            print(f"   Vision says: {answer[:100]}...")
            
            # 2. Extract coordinates from answer
            # Vision model will respond with coordinates
            # Parse them (this is simplified - in production use more robust parsing)
            coords = self._parse_coordinates(answer)
            
            if not coords:
                return {
                    "success": False,
                    "error": "Could not determine coordinates from vision",
                    "vision_answer": answer
                }
            
            x, y = coords
            print(f"   Found at approximately ({x}, {y})")
            
            # 3. Click using human movement
            return self.motor.click_at(x, y)
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _parse_coordinates(self, text: str) -> Optional[Tuple[int, int]]:
        """Parse coordinates from vision response"""
        import re
        
        # Look for patterns like (x, y) or x: 100, y: 200
        patterns = [
            r'\((\d+),\s*(\d+)\)',           # (123, 456)
            r'x[:\s]*(\d+).*?y[:\s]*(\d+)',  # x: 123, y: 456
            r'(\d+)\s*,\s*(\d+)',            # 123, 456
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                x = int(match.group(1))
                y = int(match.group(2))
                return (x, y)
        
        return None
    
    def facebook_post_visual(self, status_text: str) -> Dict:
        """
        Post to Facebook using vision + human movement
        
        Steps:
        1. Look for "What's on your mind?" box
        2. Click it
        3. Type status
        4. Find and click "Post" button
        """
        try:
            print("📱 Facebook post with vision...")
            
            # Step 1: Scroll to top (status box usually at top)
            print("\n1️⃣ Scrolling to top...")
            self.motor.scroll(5)  # Scroll up
            time.sleep(1)
            
            # Step 2: Find and click status box
            print("\n2️⃣ Finding status input box...")
            click_result = self.find_and_click("text box that says 'What's on your mind' or 'Apa yang Anda pikirkan'")
            
            if not click_result.get("success"):
                return {
                    "success": False,
                    "error": "Could not find status input box",
                    "details": click_result
                }
            
            time.sleep(1)  # Wait for input to activate
            
            # Step 3: Type status
            print("\n3️⃣ Typing status...")
            type_result = self.motor.type_text(status_text)
            
            if not type_result.get("success"):
                return type_result
            
            time.sleep(0.5)
            
            # Step 4: Find and click Post button
            print("\n4️⃣ Finding Post button...")
            post_result = self.find_and_click("button that says 'Post' or 'Kirim' or 'Posting'")
            
            if not post_result.get("success"):
                return {
                    "success": False,
                    "error": "Could not find Post button",
                    "details": post_result
                }
            
            print("\n✅ Posted to Facebook!")
            
            return {
                "success": True,
                "message": f"Posted to Facebook: {status_text[:50]}..."
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
vision_control = VisionGuidedControl()


# === Easy-to-use functions ===

def human_click(x: int, y: int) -> Dict:
    """Click at position with human-like movement"""
    return motor.click_at(x, y)


def human_type(text: str, speed: str = "normal") -> Dict:
    """Type text with human-like speed"""
    return motor.type_text(text, speed)


def human_scroll(direction: str = "down", amount: int = 3) -> Dict:
    """Scroll up or down"""
    scroll_amount = -amount if direction == "down" else amount
    return motor.scroll(scroll_amount)


def vision_click(element: str) -> Dict:
    """Use vision to find and click element"""
    return vision_control.find_and_click(element)


def facebook_post_natural(text: str = None, status: str = None) -> Dict:
    """Post to Facebook using vision + human movement"""
    # Accept both 'text' and 'status' for flexibility
    status_text = text or status
    if not status_text:
        return {"success": False, "error": "No text provided"}
    
    return vision_control.facebook_post_visual(status_text)


def get_mouse_position() -> Tuple[int, int]:
    """Get current mouse position (for testing)"""
    return pyautogui.position()


def screenshot_with_mouse() -> Dict:
    """Take screenshot and show mouse position"""
    try:
        pos = pyautogui.position()
        size = pyautogui.size()
        
        return {
            "success": True,
            "mouse_position": pos,
            "screen_size": size,
            "message": f"Mouse at {pos}, screen size {size}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
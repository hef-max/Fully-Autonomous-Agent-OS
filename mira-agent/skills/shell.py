"""
Shell and System Skills
"""
from typing import Dict
import uiautomation as auto


def read_screen_text() -> Dict:
    """Read text from active window"""
    try:
        window = auto.GetForegroundWindow()
        focused = auto.GetFocusedControl()
        
        title = window.Name if window else "Unknown"
        content = ""
        if focused and hasattr(focused, 'GetValuePattern'):
            content = focused.GetValuePattern().Value
        
        return {
            "success": True,
            "data": f"Judul: {title}\nKonten: {content[:1000]}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

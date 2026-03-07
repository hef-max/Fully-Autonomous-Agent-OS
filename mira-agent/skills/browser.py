"""
Browser Automation Skills
"""
from typing import Dict
import os
import time
import uiautomation as auto
from config import settings


def browser_search_native(query: str, auto_play: bool = False) -> Dict:
    """Open browser and navigate to URL or search"""
    
    try:
        # Try to find Chrome window
        browser_window = auto.WindowControl(searchDepth=1, ClassName='Chrome_WidgetWin_1')
        
        if not browser_window.Exists(0):
            # Fallback to OS default
            os.system(f'start {query}')
            return {"success": True, "message": "Membuka via OS Default"}

        # Focus browser and open new tab
        browser_window.SetFocus()
        browser_window.SendKeys('{Ctrl}t')  # New tab
        time.sleep(0.5)
        browser_window.SendKeys('{Ctrl}l')  # Focus address bar
        
        # Determine URL type
        clean_query = query.strip()
        
        # Check if local file
        local_path = os.path.join(settings.WORKSPACE_PATH, clean_query)
        
        if clean_query.startswith(("http://", "https://", "file:///")):
            final_url = clean_query
        elif os.path.exists(local_path) or clean_query.endswith(".html"):
            abs_path = os.path.abspath(local_path)
            formatted_path = abs_path.replace('\\', '/').replace('file:/', '')
            final_url = f"file:///{formatted_path}"
        elif "." in clean_query and " " not in clean_query:
            final_url = f"https://{clean_query}"
        else:
            # Search on Google
            search_term = clean_query.replace(' ', '+')
            final_url = f"https://www.google.com/search?q={search_term}"
            
        # Type URL and press Enter
        auto.SendKeys(final_url + '{Enter}', waitTime=0.1)
        
        if auto_play:
            time.sleep(3)
            browser_window.SendKeys('{Tab}')
            time.sleep(0.2)
            browser_window.SendKeys('{Enter}')
        
        return {"success": True, "message": f"Membuka {final_url} di tab baru."}
        
    except Exception as e:
        return {"success": False, "error": str(e)}

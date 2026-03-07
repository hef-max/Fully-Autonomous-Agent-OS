"""
Advanced Browser Automation with Selenium
Can interact with web pages: click, type, login, post, etc.
"""
from typing import Dict, Optional
import time
import os
from pathlib import Path

class BrowserAutomation:
    """
    Browser automation with full interaction capabilities
    Uses Selenium for real web interaction
    """
    
    def __init__(self):
        self.driver = None
        self.is_initialized = False
        
    def _init_driver(self):
        """Initialize Selenium WebDriver"""
        if self.is_initialized and self.driver:
            return True
        
        try:
            from selenium import webdriver
            from selenium.webdriver.edge.service import Service as EdgeService
            from selenium.webdriver.edge.options import Options as EdgeOptions

            # Chrome options
            edge_options = EdgeOptions()
            edge_options.add_argument('--no-sandbox')
            edge_options.add_argument('--disable-dev-shm-usage')
            edge_options.add_argument('--disable-extensions')
            edge_options.add_argument('--start-maximized')
            edge_options.add_argument('--log-level=3')
            edge_options.exclude_switches = ['enable-logging']
            
            # User data dir (to keep login sessions)
            # user_data_dir = Path.home() / '.mira-browser-profile'
            user_data_dir = Path.home() / '.mira-browser-profile-automation' 
            user_data_dir.mkdir(exist_ok=True)
            edge_options.add_argument('--profile-directory=MiraProfile')
            # edge_options.add_argument(f'--user-data-dir={user_data_dir}')

            driver_path = r"D:\MindCura\mira-desktop\backend\drivers\msedgedriver.exe"
            log_path = os.path.join(os.getcwd(), "browser.log")
            service = EdgeService(
                executable_path=driver_path, log_output=log_path
            )
            
            self.driver = webdriver.Edge(service=service, options=edge_options)
            self.is_initialized = True
            
            print("✅ Browser automation initialized")
            return True
            
        except ImportError:
            print("⚠️ Selenium not installed. Install: pip install selenium")
            return False
        except Exception as e:
            print(f"⚠️ Browser init error: {e}")
            return False
    
    def open_url(self, url: str) -> Dict:
        """Open URL in browser"""
        if not self._init_driver():
            return {"success": False, "error": "Browser not available"}
        
        try:
            # Add https if missing
            if not url.startswith(('http://', 'https://')):
                if '.' in url and ' ' not in url:
                    url = f'https://{url}'
                else:
                    # Search on Google
                    url = f'https://www.google.com/search?q={url.replace(" ", "+")}'
            
            self.driver.get(url)
            time.sleep(2)  # Wait for page load
            
            return {
                "success": True,
                "message": f"Opened {url}",
                "title": self.driver.title,
                "url": self.driver.current_url
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def click_element(self, selector: str, selector_type: str = "css") -> Dict:
        """
        Click element on page
        selector_type: 'css', 'xpath', 'id', 'name', 'text'
        """
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            # Map selector types
            by_map = {
                'css': By.CSS_SELECTOR,
                'xpath': By.XPATH,
                'id': By.ID,
                'name': By.NAME,
                'class': By.CLASS_NAME,
                'tag': By.TAG_NAME,
                'text': By.LINK_TEXT
            }
            
            by_type = by_map.get(selector_type, By.CSS_SELECTOR)
            
            # Wait for element and click
            element = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((by_type, selector))
            )
            element.click()
            
            return {
                "success": True,
                "message": f"Clicked element: {selector}"
            }
        except Exception as e:
            return {"success": False, "error": f"Click failed: {str(e)}"}
    
    def type_text(self, selector: str, text: str, selector_type: str = "css", 
                  clear_first: bool = True) -> Dict:
        """Type text into input field"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            by_map = {
                'css': By.CSS_SELECTOR,
                'xpath': By.XPATH,
                'id': By.ID,
                'name': By.NAME,
            }
            
            by_type = by_map.get(selector_type, By.CSS_SELECTOR)
            
            # Wait for element
            element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((by_type, selector))
            )
            
            if clear_first:
                element.clear()
            
            element.send_keys(text)
            
            return {
                "success": True,
                "message": f"Typed text into {selector}"
            }
        except Exception as e:
            return {"success": False, "error": f"Type failed: {str(e)}"}
    
    def press_enter(self, selector: Optional[str] = None) -> Dict:
        """Press Enter key (optionally on specific element)"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            from selenium.webdriver.common.keys import Keys
            from selenium.webdriver.common.by import By
            
            if selector:
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                element.send_keys(Keys.ENTER)
            else:
                # Press Enter on active element
                from selenium.webdriver.common.action_chains import ActionChains
                ActionChains(self.driver).send_keys(Keys.ENTER).perform()
            
            return {"success": True, "message": "Pressed Enter"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def wait_for_element(self, selector: str, timeout: int = 10) -> Dict:
        """Wait for element to appear"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            
            return {
                "success": True,
                "message": f"Element {selector} found",
                "text": element.text if element.text else ""
            }
        except Exception as e:
            return {"success": False, "error": f"Element not found: {str(e)}"}
    
    def get_page_info(self) -> Dict:
        """Get current page information"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            return {
                "success": True,
                "title": self.driver.title,
                "url": self.driver.current_url,
                "page_source_length": len(self.driver.page_source)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def execute_script(self, script: str) -> Dict:
        """Execute JavaScript on page"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            result = self.driver.execute_script(script)
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def take_screenshot(self, filename: str = "screenshot.png") -> Dict:
        """Take screenshot of current page"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            from config import settings
            filepath = Path(settings.WORKSPACE_PATH) / filename
            self.driver.save_screenshot(str(filepath))
            
            return {
                "success": True,
                "message": f"Screenshot saved to {filepath}",
                "path": str(filepath)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def scroll(self, direction: str = "down", amount: int = 500) -> Dict:
        """Scroll page"""
        if not self.driver:
            return {"success": False, "error": "Browser not open"}
        
        try:
            if direction == "down":
                script = f"window.scrollBy(0, {amount})"
            elif direction == "up":
                script = f"window.scrollBy(0, -{amount})"
            elif direction == "top":
                script = "window.scrollTo(0, 0)"
            elif direction == "bottom":
                script = "window.scrollTo(0, document.body.scrollHeight)"
            else:
                return {"success": False, "error": "Invalid direction"}
            
            self.driver.execute_script(script)
            return {"success": True, "message": f"Scrolled {direction}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def close(self) -> Dict:
        """Close browser"""
        if self.driver:
            try:
                self.driver.quit()
                self.driver = None
                self.is_initialized = False
                return {"success": True, "message": "Browser closed"}
            except Exception as e:
                return {"success": False, "error": str(e)}
        return {"success": True, "message": "Browser already closed"}


# Global instance
_browser = BrowserAutomation()


# === Skill Functions ===

def browser_open(url: str) -> Dict:
    """Open URL in browser"""
    return _browser.open_url(url)


def browser_click(selector: str, selector_type: str = "css") -> Dict:
    """Click element on page"""
    return _browser.click_element(selector, selector_type)


def browser_type(selector: str, text: str, selector_type: str = "css") -> Dict:
    """Type text into element"""
    return _browser.type_text(selector, text, selector_type)


def browser_enter(selector: Optional[str] = None) -> Dict:
    """Press Enter key"""
    return _browser.press_enter(selector)


def browser_wait(selector: str, timeout: int = 10) -> Dict:
    """Wait for element to appear"""
    return _browser.wait_for_element(selector, timeout)


def browser_info() -> Dict:
    """Get current page info"""
    return _browser.get_page_info()


def browser_screenshot(filename: str = "screenshot.png") -> Dict:
    """Take screenshot"""
    return _browser.take_screenshot(filename)


def browser_scroll(direction: str = "down", amount: int = 500) -> Dict:
    """Scroll page"""
    return _browser.scroll(direction, amount)


def browser_script(script: str) -> Dict:
    """Execute JavaScript"""
    return _browser.execute_script(script)


def browser_close() -> Dict:
    """Close browser"""
    return _browser.close()


# === High-level actions ===

def facebook_login(email: str, password: str) -> Dict:
    """Login to Facebook"""
    try:
        # Open Facebook
        result = _browser.open_url("https://www.facebook.com")
        if not result.get("success"):
            return result
        
        time.sleep(2)
        
        # Type email
        _browser.type_text('input[name="email"]', email, clear_first=True)
        time.sleep(0.5)
        
        # Type password
        _browser.type_text('input[name="pass"]', password, clear_first=True)
        time.sleep(0.5)
        
        # Click login button
        _browser.click_element('button[name="login"]')
        time.sleep(5)  # Wait for redirect
        
        return {"success": True, "message": "Logged in to Facebook"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def facebook_post_status(text: str) -> Dict:
    """Post status to Facebook"""
    try:
        # Check if on Facebook
        info = _browser.get_page_info()
        if 'facebook.com' not in info.get('url', ''):
            _browser.open_url("https://www.facebook.com")
            time.sleep(3)
        
        # Click "What's on your mind?" or status box
        # Different selectors for different FB layouts
        selectors = [
            'div[role="button"][aria-label*="What\'s on your mind"]',
            'div[role="button"] span:contains("What\'s on your mind")',
            'div[contenteditable="true"]'
        ]
        
        clicked = False
        for selector in selectors:
            try:
                _browser.click_element(selector)
                clicked = True
                break
            except:
                continue
        
        if not clicked:
            return {"success": False, "error": "Could not find status box"}
        
        time.sleep(1)
        
        # Type status
        # Focus on contenteditable div
        _browser.type_text('div[contenteditable="true"]', text, clear_first=False)
        time.sleep(1)
        
        # Click Post button
        post_selectors = [
            'div[aria-label="Post"]',
            'div[role="button"]:contains("Post")',
            'button:contains("Post")'
        ]
        
        for selector in post_selectors:
            try:
                _browser.click_element(selector)
                time.sleep(2)
                return {"success": True, "message": f"Posted to Facebook: {text[:50]}..."}
            except:
                continue
        
        return {"success": False, "error": "Could not find Post button"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}
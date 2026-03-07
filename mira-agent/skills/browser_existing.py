"""
Browser Connector - Connect to EXISTING browser
No need to open new browser! Just use the one already open!

Uses Chrome DevTools Protocol (CDP)
"""
from typing import Dict
import time


class ExistingBrowserConnector:
    """
    Connect to browser that's already open
    Much simpler than Selenium!
    """
    
    def __init__(self):
        self.driver = None
        self.is_connected = False
    
    def _connect_to_existing(self) -> bool:
        """Connect to existing browser via CDP"""
        try:
            from selenium import webdriver
            from selenium.webdriver.edge.options import Options as EdgeOptions
            
            print("🔌 Connecting to existing Edge browser...")
            print()
            print("⚠️ IMPORTANT: Start Edge with debugging enabled first!")
            print("   Run this command in separate terminal:")
            print()
            print('   "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe" --remote-debugging-port=9222 --user-data-dir="C:\\temp\\edge-debug"')
            print()
            print("   Or add shortcut with target:")
            print('   "C:\\...\\msedge.exe" --remote-debugging-port=9222')
            print()
            
            # Try to connect to existing session
            edge_options = EdgeOptions()
            edge_options.add_experimental_option("debuggerAddress", "localhost:9222")
            
            # No driver needed - connecting to existing!
            self.driver = webdriver.Edge(options=edge_options)
            self.is_connected = True
            
            print("✅ Connected to existing browser!")
            print(f"   Current page: {self.driver.title}")
            print(f"   URL: {self.driver.current_url}")
            print()
            
            return True
            
        except Exception as e:
            print(f"⚠️ Could not connect: {e}")
            print()
            print("Make sure Edge is running with --remote-debugging-port=9222")
            return False
    
    def connect(self) -> Dict:
        """Connect to existing browser"""
        if self._connect_to_existing():
            return {
                "success": True,
                "message": "Connected to existing browser",
                "title": self.driver.title,
                "url": self.driver.current_url
            }
        else:
            return {
                "success": False,
                "error": "Could not connect. Start Edge with --remote-debugging-port=9222"
            }
    
    def execute_script(self, script: str) -> Dict:
        """Execute JavaScript in existing browser"""
        if not self.driver:
            return {"success": False, "error": "Not connected"}
        
        try:
            result = self.driver.execute_script(script)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def click_element(self, selector: str) -> Dict:
        """Click element in existing browser"""
        if not self.driver:
            return {"success": False, "error": "Not connected"}
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            element = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
            element.click()
            
            return {"success": True, "message": f"Clicked {selector}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def type_text(self, selector: str, text: str) -> Dict:
        """Type text in existing browser"""
        if not self.driver:
            return {"success": False, "error": "Not connected"}
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            element.clear()
            element.send_keys(text)
            
            return {"success": True, "message": f"Typed into {selector}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_page_info(self) -> Dict:
        """Get info about current page"""
        if not self.driver:
            return {"success": False, "error": "Not connected"}
        
        try:
            return {
                "success": True,
                "title": self.driver.title,
                "url": self.driver.current_url
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def navigate_to(self, url: str) -> Dict:
        """Navigate existing browser to URL"""
        if not self.driver:
            return {"success": False, "error": "Not connected"}
        
        try:
            if not url.startswith(('http://', 'https://')):
                url = f'https://{url}'
            
            self.driver.get(url)
            time.sleep(2)
            
            return {
                "success": True,
                "message": f"Navigated to {url}",
                "title": self.driver.title
            }
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
_existing_browser = ExistingBrowserConnector()


# === Easy-to-use functions ===

def browser_connect() -> Dict:
    """Connect to existing browser"""
    return _existing_browser.connect()


def browser_existing_click(selector: str) -> Dict:
    """Click element in existing browser"""
    return _existing_browser.click_element(selector)


def browser_existing_type(selector: str, text: str) -> Dict:
    """Type text in existing browser"""
    return _existing_browser.type_text(selector, text)


def browser_existing_goto(url: str) -> Dict:
    """Navigate existing browser to URL"""
    return _existing_browser.navigate_to(url)


def browser_existing_info() -> Dict:
    """Get current page info"""
    return _existing_browser.get_page_info()


def browser_existing_script(script: str) -> Dict:
    """Execute JavaScript in existing browser"""
    return _existing_browser.execute_script(script)


# === HIGH-LEVEL ACTIONS ===

def facebook_post_existing(text: str) -> Dict:
    """Revisi: Menggunakan insertText dan deteksi tombol yang lebih cerdas"""
    try:
        script = f"""
(async () => {{
    const box = document.querySelector('div[role="textbox"]');
    if (!box) return {{success: false, error: "Kotak tidak ditemukan"}};
    
    box.focus();
    // Gunakan insertText agar terlihat seperti diketik
    document.execCommand('insertText', false, `{text}`);
    
    // STOP DI SINI: Jangan tambahkan logika klik tombol 'Kirim'
    return {{success: true, message: "Teks sudah dimasukkan. Silakan Anda klik Kirim."}};
}})();
"""
        result = _existing_browser.execute_script(script)
        # Pastikan kita mengembalikan hasil dari skrip, bukan sekadar 'Done'
        return result if result else {"success": False, "error": "Gagal mengeksekusi skrip"}
    except Exception as e:
        return {"success": False, "error": str(e)}
"""
MIRA with Open Interpreter OS Mode
TRUE human-like agent - NO drivers!

Based on: https://docs.openinterpreter.com/guides/os-mode
Like: Movie HER - real OS assistant
"""
import os
from typing import Dict
from config import settings


class MiraOSAgent:
    """
    MIRA as OS-level agent using Open Interpreter
    
    Features:
    - Sees screen (vision)
    - Thinks (LLM reasoning)
    - Acts like human (mouse + keyboard)
    - NO drivers, NO automation tricks
    - Pure human-like interaction
    """
    
    def __init__(self):
        self.interpreter = None
        self.enabled = False
        
        try:
            from interpreter import interpreter
            
            self.interpreter = interpreter

            self.interpreter.llm.context_window = 8192
            
            # Max tokens (from your command)
            self.interpreter.llm.max_tokens = 204
            
            # Enable OS mode (KEY!)
            self.interpreter.os = True
            
            # Auto-run (no confirmation)
            self.interpreter.auto_run = True
            
            self.interpreter.safe_mode = "off"
            interpreter.verbose = False

            # Configure LLM
            # Option 1: Groq (multimodal + free!)
            if settings.GROQ_API_KEY:
                self.interpreter.llm.model = "groq/llama-3.2-11b-vision"
                self.interpreter.llm.api_key = settings.GROQ_API_KEY
                self.interpreter.vision = True
                print("✅ MIRA OS Agent (Groq multimodal)")
            
            # Option 2: OpenAI (better but paid)
            elif hasattr(settings, 'OPENAI_API_KEY') and settings.OPENAI_API_KEY:
                self.interpreter.llm.model = "gpt-4o"
                self.interpreter.llm.api_key = settings.OPENAI_API_KEY
                print("✅ MIRA OS Agent (GPT-4o)")
            
            # Option 3: Local (free but slower)
            else:
                self.interpreter.llm.model = "ollama/llava"
                self.interpreter.local = True
                print("✅ MIRA OS Agent (Local LLaVA)")
            
            # Enable computer control
            self.interpreter.computer.import_computer_api = True
            
            self.enabled = True
            print("   Mode: OS Control (like human!)")
            print("   Tools: Screenshot + Mouse + Keyboard")
            
        except ImportError:
            print("⚠️ Open Interpreter not installed")
            print("   Install: pip install open-interpreter")
            self.enabled = False
        except Exception as e:
            print(f"⚠️ MIRA OS Agent init failed: {e}")
            self.enabled = False
    
    def execute(self, task: str) -> Dict:
        """
        Execute task using OS-level control
        Agent will see, think, and act like human!
        
        Args:
            task: Natural language task
            
        Examples:
            execute("Post to Facebook: Hello World")
            execute("Create a folder called Projects")
            execute("Open Chrome and search for AI news")
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "MIRA OS Agent not available"
            }
        
        try:
            print(f"\n🤖 MIRA: Executing '{task}'")
            print("   (Acting like human with mouse + keyboard...)\n")
            
            # Let Open Interpreter handle it!
            # It will:
            # 1. See screen (screenshot)
            # 2. Understand task
            # 3. Plan actions
            # 4. Execute with mouse + keyboard
            # 5. Verify result
            # ALL like human!
            
            response = self.interpreter.chat(task)
            
            # Extract result
            if response:
                return {
                    "success": True,
                    "message": "Task completed",
                    "details": response
                }
            else:
                return {
                    "success": False,
                    "error": "Task failed or incomplete"
                }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def reset(self):
        """Reset conversation history"""
        if self.interpreter:
            self.interpreter.reset()


# Global instance
mira_os = MiraOSAgent()


# === Easy-to-use functions ===

def mira_execute(task: str) -> Dict:
    """
    Execute task using MIRA OS agent
    Agent acts like human - sees, thinks, uses mouse + keyboard!
    
    Examples:
        mira_execute("Post to Facebook: Hello!")
        mira_execute("Open calculator and compute 25 * 48")
        mira_execute("Create new folder Desktop/Projects")
    """
    return mira_os.execute(task)


def mira_os_enabled() -> bool:
    """Check if MIRA OS agent is available"""
    return mira_os.enabled


# === Skill wrappers for common tasks ===

def os_facebook_post(text: str) -> Dict:
    """Post to Facebook using OS control"""
    return mira_execute(f"Post this status to Facebook: {text}")


def os_file_create(path: str, content: str = "") -> Dict:
    """Create file using OS control"""
    return mira_execute(f"Create a file at {path} with content: {content}")


def os_folder_create(path: str) -> Dict:
    """Create folder using OS control"""
    return mira_execute(f"Create a folder at {path}")


def os_browser_open(url: str) -> Dict:
    """Open URL in browser using OS control"""
    return mira_execute(f"Open {url} in the browser")


def os_search_web(query: str) -> Dict:
    """Search the web using OS control"""
    return mira_execute(f"Search the web for: {query}")
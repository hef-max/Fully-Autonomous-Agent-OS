"""
Action Executor - WITH MIRA OS (Open Interpreter)
Routes actions to appropriate skills
"""
from typing import Dict, Optional
import inspect

# Import all skills
from skills.file_ops import file_write, file_read, file_list, file_delete, dir_create
from skills.browser import browser_search_native
from skills.code_runner import execute_shell_native
from skills.shell import read_screen_text
from agent.vision import mira_look

# Import MIRA OS (Open Interpreter - like HER!)
try:
    from skills.mira_os import (
        mira_execute,
        mira_os_enabled,
        os_facebook_post,
        os_file_create,
        os_folder_create,
        os_browser_open
    )
    MIRA_OS_AVAILABLE = True
except ImportError:
    MIRA_OS_AVAILABLE = False
    print("⚠️ MIRA OS not available (install: pip install open-interpreter)")

# Import human movement (PyAutoGUI backup)
from skills.vision_control import (
    human_click,
    human_type,
    human_scroll,
    get_mouse_position,
)


def execute_action(action_type: str, params: Dict, memory=None) -> Optional[Dict]:
    """Execute the planned action"""
    
    if action_type == "answer_only":
        return None
    
    # Map action to executor
    executors = {
        # File operations
        "file_write": file_write,
        "file_read": file_read,
        "file_list": file_list,
        "file_delete": file_delete,
        "dir_create": dir_create,
        
        # Code & shell
        "code_run": execute_shell_native,
        "shell_command": execute_shell_native,
        
        # Basic browser (legacy)
        "browser_search": browser_search_native,
        
        # Human movement (PyAutoGUI)
        "human_click": human_click,
        "human_type": human_type,
        "human_scroll": human_scroll,
        "get_mouse_position": get_mouse_position,
        
        # Vision
        "read_screen": read_screen_text,
        "mira_look": mira_look,
    }
    
    # Add MIRA OS actions if available
    if MIRA_OS_AVAILABLE:
        executors.update({
            "mira_execute": mira_execute,
            "os_facebook_post": os_facebook_post,
            "os_file_create": os_file_create,
            "os_folder_create": os_folder_create,
            "os_browser_open": os_browser_open,
        })
    
    executor = executors.get(action_type)
    if not executor:
        return {"success": False, "error": f"Unknown action: {action_type}"}
    
    try:
        # Special handling for browser_search_native
        if executor == browser_search_native:
            search_value = params.get("query") or params.get("url") or params.get("search_term")
            if not search_value:
                return {"success": False, "error": "Missing 'query' parameter"}
            should_play = params.get("play", False)
            filtered_params = {"query": search_value, "auto_play": should_play}
        
        # Special handling for MIRA OS actions
        elif action_type == "mira_execute":
            # Expects 'task' parameter
            task = params.get("task") or params.get("goal") or params.get("command")
            if not task:
                return {"success": False, "error": "Missing 'task' parameter for mira_execute"}
            filtered_params = {"task": task}
        
        elif action_type == "os_facebook_post":
            # Expects 'text' parameter
            text = params.get("text") or params.get("content") or params.get("status")
            if not text:
                return {"success": False, "error": "Missing 'text' parameter"}
            filtered_params = {"text": text}
        
        else:
            # Filter params to match function signature
            sig = inspect.signature(executor)
            valid_params = sig.parameters.keys()
            filtered_params = {k: v for k, v in params.items() if k in valid_params}
        
        # Execute the action
        result = executor(**filtered_params)
        
        # Ensure result is a dict
        if result is None:
            return {"success": True, "message": "Action completed"}
        
        return result
        
    except Exception as e:
        return {"success": False, "error": f"Execution error: {str(e)}"}
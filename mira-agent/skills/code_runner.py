"""
Code Execution Skills
"""
from typing import Dict
import os
from config import settings


def execute_shell_native(command: str) -> Dict:
    """Execute shell command in new CMD window"""
    try:
        # Open new CMD window
        full_cmd = f'start cmd /K "cd /d {settings.WORKSPACE_PATH} && {command}"'
        os.system(full_cmd)
        
        return {
            "success": True,
            "message": f"Perintah '{command}' dijalankan di jendela CMD baru."
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

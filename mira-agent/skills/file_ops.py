"""
File Operations Skills
"""
from typing import Dict
import os
from config import settings


def file_write(path: str, content: str) -> Dict:
    """Write content to file"""
    try:
        file_path = settings.WORKSPACE_PATH / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "message": f"File {path} berhasil dibuat"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def file_read(path: str) -> Dict:
    """Open file with default application"""
    try:
        file_path = settings.WORKSPACE_PATH / path
        if not file_path.exists():
            return {"success": False, "error": f"File {path} tidak ada."}
            
        # Open file with default application
        if os.name == 'nt':  # Windows
            os.startfile(file_path)
        elif os.name == 'posix':  # Linux/Mac
            os.system(f'xdg-open "{file_path}" 2>/dev/null || open "{file_path}"')
        
        return {
            "success": True,
            "message": f"Mira sudah membuka {path} untukmu."
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def file_list(path: str = ".") -> Dict:
    """List files in directory"""
    try:
        dir_path = settings.WORKSPACE_PATH / path
        files = [item.name for item in dir_path.iterdir()]
        file_names = ", ".join(files) if files else "Folder kosong"
        
        return {
            "success": True,
            "files": files,
            "message": f"Isi folder saat ini: {file_names}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def dir_create(path: str) -> Dict:
    """Create directory"""
    try:
        dir_path = settings.WORKSPACE_PATH / path
        dir_path.mkdir(parents=True, exist_ok=True)
        return {"success": True, "message": f"Folder {path} berhasil dibuat"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def file_delete(path: str) -> Dict:
    """Delete file"""
    try:
        file_path = settings.WORKSPACE_PATH / path
        if file_path.exists():
            os.remove(file_path)
            return {"success": True, "message": f"File '{path}' telah dihapus dari workspace."}
        else:
            return {"success": False, "error": f"File '{path}' tidak ditemukan."}
    except Exception as e:
        return {"success": False, "error": str(e)}

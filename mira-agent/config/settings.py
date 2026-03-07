"""
Configuration Management
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings"""
    
    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    MOONDREAM_API_KEY: str = os.getenv("MOONDREAM_API_KEY", "")
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://mira_user:mira_password@localhost:5432/mira_db"
    )
    
    # LLM Models
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    # Workspace
    WORKSPACE_PATH: Path = Path(os.getenv("WORKSPACE_PATH", "./agent_workspace"))
    
    # TTS
    USE_TTS: bool = os.getenv("USE_TTS", "False").lower() == "true"
    PIPER_MODEL_PATH: str = os.getenv(
        "PIPER_MODEL_PATH",
        "./models/id_ID-fadmi_tts-medium.onnx"
    )
    
    # Permissions
    PERMISSION_LEVEL: str = os.getenv("PERMISSION_LEVEL", "ADVANCED")
    
    def __init__(self):
        """Initialize settings and create workspace"""
        self.WORKSPACE_PATH.mkdir(parents=True, exist_ok=True)
    
    @property
    def database_config(self) -> dict:
        """Get database configuration"""
        return {
            "url": self.DATABASE_URL,
            "pool_size": 10,
            "max_overflow": 20,
            "pool_pre_ping": True
        }

# Global settings instance
settings = Settings()

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration settings for the agent"""
    
    # LLM Configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307")
    
    # Agent Loop Settings
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "3"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
    
    # Database & Storage
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/meetings.db")
    MEMORY_PATH = os.getenv("MEMORY_PATH", "data/memory.json")
    LOG_PATH = os.getenv("LOG_PATH", "logs/audit.log")
    
    # API
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    
    # Ensure data directory exists
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        import os
        directories = ["data", "logs"]
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)

# Create directories on import
Config.ensure_directories()
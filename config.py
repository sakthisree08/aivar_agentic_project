import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration settings for the agent"""
    
    # LLM Configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
    
    # OpenAI (optional)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Groq (free)
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")
    
    # Gemini (optional)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    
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
    
    @classmethod
    def ensure_directories(cls):
        import os
        directories = ["data", "logs"]
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)

Config.ensure_directories()
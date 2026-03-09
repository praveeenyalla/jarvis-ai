"""
JARVIS AI - Configuration Management
Centralized configuration for all modules
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

class Config:
    """Main configuration class"""
    
    # Base directories
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data"
    LOGS_DIR = BASE_DIR / "logs"
    
    # API Configuration (NOT USED - Local AI only)
    OPENAI_API_KEY = os.getenv("GPT_OSS_API_KEY")
    OPENAI_BASE_URL = os.getenv("GPT_OSS_BASE_URL", "https://api.openai.com/v1")
    OPENAI_MODEL = os.getenv("GPT_OSS_MODEL", "gpt-4")
    USE_REMOTE_LLM = os.getenv("USE_REMOTE_LLM", "false").lower() == "true"
    REMOTE_TIMEOUT_SECONDS = int(os.getenv("REMOTE_TIMEOUT_SECONDS", "5"))
    REMOTE_TEMPERATURE = float(os.getenv("REMOTE_TEMPERATURE", "0.4"))
    REMOTE_MAX_TOKENS = int(os.getenv("REMOTE_MAX_TOKENS", "600"))
    
    # Voice Configuration
    TTS_ENABLED = os.getenv("TTS_ENABLED", "true").lower() == "true"
    STT_ENABLED = os.getenv("STT_ENABLED", "false").lower() == "true"
    VOICE_RATE = int(os.getenv("VOICE_RATE", "180"))
    EDGE_TTS_VOICE = os.getenv("EDGE_TTS_VOICE", "en-US-GuyNeural")
    WAKE_WORD = os.getenv("WAKE_WORD", "jarvis")
    WAKE_WORD_REQUIRED = os.getenv("WAKE_WORD_REQUIRED", "true").lower() == "true"
    WAKE_SESSION_SECONDS = int(os.getenv("WAKE_SESSION_SECONDS", "45"))
    VOICE_LISTEN_TIMEOUT = int(os.getenv("VOICE_LISTEN_TIMEOUT", "5"))
    VOICE_PHRASE_TIME_LIMIT = int(os.getenv("VOICE_PHRASE_TIME_LIMIT", "20"))
    VOICE_END_SILENCE_SECONDS = float(os.getenv("VOICE_END_SILENCE_SECONDS", "2.2"))
    AUTO_LISTEN_ON_START = os.getenv("AUTO_LISTEN_ON_START", "false").lower() == "true"
    VOICE_ONLY_MODE = os.getenv("VOICE_ONLY_MODE", "false").lower() == "true"
    RESPONSE_DEADLINE_SECONDS = int(os.getenv("RESPONSE_DEADLINE_SECONDS", "5"))
    
    # Memory Configuration
    MEMORY_DB_PATH = BASE_DIR / "data" / "jarvis_memory.db"
    KNOWLEDGE_GRAPH_PATH = BASE_DIR / "data" / "knowledge_graph.json"
    CONVERSATION_HISTORY_PATH = BASE_DIR / "data" / "conversations.json"
    MAX_SHORT_TERM_MEMORY = int(os.getenv("MAX_SHORT_TERM_MEMORY", "500"))  # messages
    
    # Learning Configuration
    LEARNING_ENABLED = True
    FEEDBACK_LEARNING = True
    PREFERENCE_TRACKING = True
    
    # Research Configuration
    SEARCH_ENGINE = os.getenv("SEARCH_ENGINE", "duckduckgo")  # duckduckgo, google
    MAX_SEARCH_RESULTS = 5
    AUTO_SUMMARIZE = True
    
    # Task Execution
    ALLOW_FILE_OPERATIONS = True
    ALLOW_SYSTEM_COMMANDS = False  # Set to True to allow system commands
    TASK_TIMEOUT = 300  # seconds
    ALLOWED_APP_LAUNCH = [
        app.strip().lower()
        for app in os.getenv(
            "ALLOWED_APP_LAUNCH",
            "notepad,vscode,visual studio code,codex,antigravity,chrome,edge,browser",
        ).split(",")
        if app.strip()
    ]
    
    # Web Dashboard
    WEB_DASHBOARD_ENABLED = os.getenv("WEB_DASHBOARD_ENABLED", "true").lower() == "true"
    DASHBOARD_HOST = os.getenv("DASHBOARD_HOST", "127.0.0.1")
    DASHBOARD_PORT = int(os.getenv("DASHBOARD_PORT", "5000"))
    ASSISTANT_ALWAYS_ON_TOP = os.getenv("ASSISTANT_ALWAYS_ON_TOP", "true").lower() == "true"
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = BASE_DIR / "logs" / "jarvis.log"
    
    # Personality
    PERSONALITY = {
        "name": "JARVIS",
        "style": "professional",  # professional, friendly, casual
        "verbosity": "balanced",  # concise, balanced, detailed
        "formality": "polite"     # casual, polite, formal
    }
    
    # User Preferences (loaded from file)
    USER_NAME = os.getenv("USER_NAME", "Sir")
    USER_PREFERENCES = {}

    # Owner Trust Mode
    OWNER_MODE_ENABLED = os.getenv("OWNER_MODE_ENABLED", "false").lower() == "true"
    OWNER_PASSCODE = os.getenv("OWNER_PASSCODE", "")
    OWNER_UNLOCK_COMMAND = os.getenv("OWNER_UNLOCK_COMMAND", "authenticate")
    OWNER_AUTH_VALID_DAYS = int(os.getenv("OWNER_AUTH_VALID_DAYS", "7"))

# Global config instance
config = Config()

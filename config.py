# -------------------------
# Application
# -------------------------

APP_NAME: str = "AI Media Assistant"
APP_VERSION: str = "4.3"


# -------------------------
# Ollama
# -------------------------

MODEL: str = "gemma3:12b"
OLLAMA_URL: str = "http://localhost:11434/api/chat"
AI_TEMPERATURE: float = 0.0

# These allow future use of different models
ANALYSIS_MODEL: str = MODEL
METADATA_MODEL: str = MODEL


# -------------------------
# Metadata Limits
# -------------------------

MAX_KEYWORDS: int = 49
MAX_TITLE_LENGTH: int = 200
MAX_DESCRIPTION_LENGTH: int = 2000
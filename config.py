from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    # Paths
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR / "data"
    CHROMA_DIR = DATA_DIR / "chroma"
    DB_PATH = DATA_DIR / "memories.db"

    # API
    GLM_API_KEY = os.getenv("GLM_API_KEY", "")
    GLM_API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    GLM_MODEL = "glm-4-flash"

    # Embeddings
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DEVICE = "cpu"

    # Memory
    MEMORY_FOLDERS = ["personal", "saige", "projects", "people", "general"]
    MAX_MEMORIES_IN_CONTEXT = 10
    MAX_CONVERSATIONS_IN_CONTEXT = 5

    # Voice
    WHISPER_MODEL = "base"
    AUDIO_SAMPLE_RATE = 16000
    AUDIO_CHUNK_SIZE = 1024

    # UI
    ORB_REFRESH_RATE = 60
    ORB_COLORS = {
        "idle": "#9D4EDD",
        "listening": "#C77DFF",
        "thinking": "#7B2CBF",
        "speaking": "#E0AAFF"
    }

    # LLM
    MAX_TOKENS = 2000
    TEMPERATURE = 0.7
    CONVERSATION_HISTORY_LENGTH = 10

    @classmethod
    def init_directories(cls):
        """Create necessary directories."""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.CHROMA_DIR.mkdir(exist_ok=True)

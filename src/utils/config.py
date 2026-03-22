import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load environment variables from .env file (at project root)
load_dotenv()


class Settings(BaseModel):
    """Application settings loaded from environment variables."""

    # Ollama / LLM settings
    ollama_base_url: str = Field(
        default="http://192.168.1.199:11434/v1",
        description="Base URL for Ollama API (OpenAI-compatible)",
    )
    embedding_model: str = Field(
        default="nomic-embed-text", description="Ollama embedding model name"
    )
    llm_model: str = Field(
        default="llama3.2:latest", description="Ollama LLM model name"
    )

    # Chunking
    chunk_size: int = Field(
        default=500, description="Approximate number of characters per chunk"
    )
    chunk_overlap: int = Field(
        default=50, description="Number of overlapping characters between chunks"
    )

    # Directories (resolved to absolute paths)
    data_dir: Path = Field(default=Path("data"), description="Root data directory")
    user_knowledge_dir: Path = Field(
        default=Path("data/user_knowledge"),
        description="Directory containing user-facing markdown documents",
    )
    metadata_db_path: Path = Field(
        default=Path("data/metadata/rag_metadata.db"),
        description="SQLite database for chunk metadata",
    )
    chroma_persist_dir: Path = Field(
        default=Path("data/chroma_db"),
        description="Directory for ChromaDB persistent storage",
    )

    # ChromaDB
    collection_name: str = Field(
        default="amptudix_user_knowledge", description="Name of the ChromaDB collection"
    )

    # Logging
    log_level: str = Field(
        default="INFO", description="Logging level (DEBUG, INFO, WARNING, ERROR)"
    )

    def resolve_paths(self):
        """Convert relative paths to absolute paths relative to project root."""
        # Get the project root directory (where .env is located)
        root = Path(__file__).parent.parent.parent
        self.data_dir = (root / self.data_dir).resolve()
        self.user_knowledge_dir = (root / self.user_knowledge_dir).resolve()
        self.metadata_db_path = (root / self.metadata_db_path).resolve()
        self.chroma_persist_dir = (root / self.chroma_persist_dir).resolve()

        # Ensure directories exist (create parent for metadata db)
        self.user_knowledge_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_db_path.parent.mkdir(parents=True, exist_ok=True)
        self.chroma_persist_dir.mkdir(parents=True, exist_ok=True)

    class Config:
        # Allow extra fields from environment
        extra = "ignore"


# Singleton instance
_settings = None


def get_settings() -> Settings:
    """Return the singleton Settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings(
            ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "nomic-embed-text"),
            llm_model=os.getenv("LLM_MODEL", "llama3.2:latest"),
            chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "50")),
            data_dir=Path(os.getenv("DATA_DIR", "data")),
            user_knowledge_dir=Path(
                os.getenv("USER_KNOWLEDGE_DIR", "data/user_knowledge")
            ),
            metadata_db_path=Path(
                os.getenv("METADATA_DB_PATH", "data/metadata/rag_metadata.db")
            ),
            chroma_persist_dir=Path(os.getenv("CHROMA_PERSIST_DIR", "data/chroma_db")),
            collection_name=os.getenv("COLLECTION_NAME", "amptudix_user_knowledge"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
        _settings.resolve_paths()
    return _settings

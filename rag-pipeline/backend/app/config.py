import os

# Directories
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploaded")
DB_PATH = os.path.join(BASE_DIR, "metadata.db")

# Embeddings and LLM provider
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_PROVIDER = "openai"  # or "gemini", etc.

# Ensure upload folder exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

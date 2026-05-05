import os

# Embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chroma DB
CHROMA_COLLECTION_NAME = "er_knowledge"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "knowledge_base.json")
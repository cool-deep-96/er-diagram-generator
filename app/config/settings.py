import os

# Embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chroma DB
CHROMA_COLLECTION_NAME = "er_knowledge"

####################################################
# Local SLM inference mode.
# Change only this value when you want to switch inference backends.
# Supported values: "huggingface", "ollama", "none"
LLM_PROVIDER = "huggingface"
# LLM_PROVIDER = "ollama"
# LLM_PROVIDER = "none"
#####################################################

# Ollama backend
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "gemma2:2b"
OLLAMA_TIMEOUT_SECONDS = 30

# Hugging Face Transformers backend
HF_MODEL = "Qwen/Qwen2.5-1.5B-Instruct" # 3GB
# HF_MODEL = "Qwen/Qwen2.5-0.5B-Instruct" # 1GB
HF_DEVICE = "cuda" # cuda -> to use gpu or auto -> any device
HF_MAX_NEW_TOKENS = 512
HF_TEMPERATURE = 0.1
HF_LOCAL_FILES_ONLY = True # False -> only first time to download otherwise Keep true

# When True, the selected SLM refines every pipeline run.
# When False, the behavior tree only calls it as a fallback/refinement step.
SLM_ALWAYS_REFINE = True

# Weighted inference defaults
ACCEPT_THRESHOLD = 0.75
WARN_THRESHOLD = 0.50
INFERENCE_WEIGHTS = {
    "rule": 0.20,
    "dependency": 0.25,
    "rag": 0.25,
    "slm": 0.25,
    "consistency": 0.05,
}

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "knowledge_base.json")

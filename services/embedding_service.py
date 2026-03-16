import os
import numpy as np
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai

from functools import lru_cache

@lru_cache(maxsize=100)
def get_embedding(text: str) -> list:
    """
    Generates an embedding for the given text using Gemini.
    Cached to prevent redundant API calls.
    """
    client = get_client()
    if not client:
        return []
    
    # Try multiple model names for embeddings
    models_to_try = [
        "models/text-embedding-004",
        "models/embedding-001",
        "text-embedding-004",
        "embedding-001"
    ]
    for model_name in models_to_try:
        try:
            response = genai.embed_content(
                model=model_name,
                content=text,
                task_type="question_answering"
            )
            return response['embedding']
        except Exception as e:
            print(f"DEBUG: Embedding Model {model_name} failed: {e}")
            continue
    # FINAL FALLBACK (If all fail)
    print("WARNING: Embedding API failed/Rate limited. Using random vector fallback.")
    import random
    return [random.uniform(-1, 1) for _ in range(768)] # 768 is default Gemini embedding size

def cosine_similarity(v1, v2):
    # ... (unchanged)
    """
    Calculates cosine similarity between two vectors.
    """
    if not v1 or not v2:
        return 0.0
    
    v1 = np.array(v1)
    v2 = np.array(v2)
    
    dot_product = np.dot(v1, v2)
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    
    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0
        
    return dot_product / (norm_v1 * norm_v2)

def is_duplicate(new_text: str, existing_embeddings: list, threshold: float = 0.9) -> bool:
    """
    Checks if a new question is a duplicate of any existing questions based on embedding similarity.
    """
    new_embedding = get_embedding(new_text)
    if not new_embedding:
        return False
        
    for existing_emb in existing_embeddings:
        if cosine_similarity(new_embedding, existing_emb) > threshold:
            return True
            
    return False

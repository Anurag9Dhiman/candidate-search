import faiss
import numpy as np
import pickle
import ollama
from sentence_transformers import SentenceTransformer

INDEX_FILE = "candidates.index"
METADATA_FILE = "candidates_meta.pkl"
MODEL_NAME = "all-MiniLM-L6-v2"
OLLAMA_MODEL = "llama3.2"

# Global lazy loaded objects
_index = None
_meta = None
_embed_model = None

def load_resources():
    global _index, _meta, _embed_model
    if _index is None:
        _index = faiss.read_index(INDEX_FILE)
    if _meta is None:
        with open(METADATA_FILE, "rb") as f:
            _meta = pickle.load(f)
    if _embed_model is None:
        _embed_model = SentenceTransformer(MODEL_NAME)

def retrieve_top_k(query, k=50):
    load_resources()
    q_emb = _embed_model.encode([query])
    q_emb = np.array(q_emb).astype("float32")
    faiss.normalize_L2(q_emb)
    
    distances, indices = _index.search(q_emb, k)
    
    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx != -1:
            candidate = _meta[idx]
            candidate['_similarity'] = float(dist)
            results.append(candidate)
    return results

def llm_rerank(query, candidates, top_n=20):
    """
    Reranks the candidates using local LLM to see if they truly match intent and constraints.
    Returns the top N candidates with explanations.
    """
    ranked_results = []
    
    for c in candidates:
        # Give LLM a concise profile
        profile_text = c.get('text_profile', str(c))
        
        prompt = f"""You are an expert tech recruiter ranking candidates for a query.
Query: "{query}"

Candidate Profile:
{profile_text}

Does this candidate strongly match the INTENT and SPECIFIC CONSTRAINTS of the query?
Respond strictly in this format:
SCORE: [0 to 10]
REASONING: [1-2 sentences explaining why they match or fail constraints]

Only return the SCORE and REASONING. Nothing else."""

        try:
            response = ollama.chat(model=OLLAMA_MODEL, messages=[
                {'role': 'system', 'content': 'You evaluate candidates objectively.'},
                {'role': 'user', 'content': prompt}
            ])
            text = response['message']['content']
            
            score_line = [line for line in text.split('\\n') if 'SCORE:' in line.upper()]
            reason_line = [line for line in text.split('\\n') if 'REASONING:' in line.upper()]
            
            score = 0
            if score_line:
                # rough parse
                try:
                    score = float(score_line[0].upper().replace('SCORE:', '').strip())
                except:
                    score = 0
                    
            explanation = reason_line[0].replace('REASONING:', '').strip() if reason_line else text.strip()
            
            # Save for UI
            c['_llm_score'] = score
            c['_explanation'] = explanation
            ranked_results.append(c)
        except Exception as e:
            c['_llm_score'] = 0
            c['_explanation'] = f"LLM parsing failed: {e}"
            ranked_results.append(c)
            
    # Sort by LLM score descending, then FAISS similarity
    ranked_results.sort(key=lambda x: (x['_llm_score'], x['_similarity']), reverse=True)
    return ranked_results[:top_n]

def run_search(query):
    print(f"Retrieving for: '{query}'")
    top_k = retrieve_top_k(query, k=50)
    print("Re-ranking with LLM...")
    final_results = llm_rerank(query, top_k, top_n=20)
    return final_results

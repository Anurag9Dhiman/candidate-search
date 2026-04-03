import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pickle
import os

MODEL_NAME = "all-MiniLM-L6-v2"
INDEX_FILE = "candidates.index"
METADATA_FILE = "candidates_meta.pkl"

def create_rich_text(row):
    """Dynamically combine all text columns into a single descriptive string."""
    parts = []
    # Drop columns that are completely meaningless or PII if you want, but here we include all available context
    for col, val in row.items():
        if pd.notna(val) and str(val).strip() != "":
            parts.append(f"{col}: {val}")
    return " \n ".join(parts)

def build_index():
    print("Loading candidate data...")
    if not os.path.exists("candidates_cleaned.csv"):
        print("candidates_cleaned.csv not found! Run data_pipeline.py first.")
        return
        
    df = pd.read_csv("candidates_cleaned.csv")
    
    # Optional: Fill NA with empty string just to avoid errors
    df = df.fillna("")
    
    print("Building rich text profiles...")
    df['text_profile'] = df.apply(create_rich_text, axis=1)
    
    print(f"Loading embedding model ({MODEL_NAME})...")
    model = SentenceTransformer(MODEL_NAME)
    
    print("Generating embeddings (this may take a minute)...")
    texts = df['text_profile'].tolist()
    embeddings = model.encode(texts, show_progress_bar=True)
    embeddings = np.array(embeddings).astype("float32")
    
    print("Building FAISS index...")
    # Normalize for cosine similarity (Inner Product on normalized vectors)
    faiss.normalize_L2(embeddings)
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    
    print(f"Saving index with {index.ntotal} vectors to {INDEX_FILE}...")
    faiss.write_index(index, INDEX_FILE)
    
    print("Saving metadata...")
    # We save the original dataframe to retrieve the candidate info when we search
    with open(METADATA_FILE, "wb") as f:
        pickle.dump(df.to_dict('records'), f)
        
    print("Done!")

if __name__ == "__main__":
    build_index()

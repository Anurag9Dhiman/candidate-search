import base64
import zlib
import requests

mermaid_code = """
graph TD
    A[Natural Language Query] --> B[SentenceTransformer Embedding]
    B -->|Cosine Similarity| C[(FAISS Vector Index)]
    C -->|Top 50 Fast Matches| D[Ollama Local LLaMa-3.2]
    D -->|Re-ranks with 1-10 Score + Reasoning| E[Streamlit UI: Top 20]
"""

def save_diagram():
    print("Generating flowchart PNG...")
    compressed = zlib.compress(mermaid_code.encode('utf-8'))
    payload = base64.urlsafe_b64encode(compressed).decode('ascii')

    url = f"https://kroki.io/mermaid/png/{payload}"
    r = requests.get(url)
    
    if r.status_code == 200:
        with open("flowchart.png", "wb") as f:
            f.write(r.content)
        print("Successfully generated flowchart.png")
    else:
        print(f"Error fetching from api: {r.status_code} - {r.text}")

if __name__ == "__main__":
    save_diagram()

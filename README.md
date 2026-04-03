# Candidate Semantic Search System

## Overview
A two-stage RAG (Retrieval-Augmented Generation) semantic search system designed to evaluate candidates against natural language queries using 100% open-source tools.

**Stage 1:** FAISS vector search via `all-MiniLM-L6-v2` for high-recall semantic filtering.
**Stage 2:** Local LLM reasoning via Ollama (`llama3.2`) for high-precision constraint checking and scoring.

## Requirements
*   Python 3.9+
*   [Ollama](https://ollama.com/) installed locally and running.

## Installation

1. Clone or download this directory.
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start Ollama and download the model:
   ```bash
   ollama pull llama3.2
   ```

## Running the Pipeline

**1. Data Ingestion:**
Downloads the Google Sheet directly and unifies the candidate dumps.
```bash
python data_pipeline.py
```

**2. Vector Indexing:**
Embeds the candidate data and builds the FAISS index locally.
```bash
python indexer.py
```

**3. Launch the App:**
Starts the Streamlit interface to execute natural language queries.
```bash
streamlit run app.py
```

# Search and Relevance System Analysis

## 1. Approach
**What did I build?**
I built a two-stage **Candidate Search System** tailored to handle both precise requirement queries ("Python, 4+ years") and intentionally vague, intent-driven queries ("not a job hopper", "not just yaml pushers").

**System Flowchart:**
```mermaid
graph TD
    A[Natural Language Query] --> B[SentenceTransformer Embedding]
    B -->|Cosine Similarity| C[(FAISS Vector Index)]
    C -->|Top 50 Fast Matches| D[Ollama Local LLaMa-3.2]
    D -->|Re-ranks with 1-10 Score + Reasoning| E[Streamlit UI: Top 20]
```

**Architecture (How & Why):**
1. **Stage 1 (Retrieval - FAISS + SentenceTransformers):**
   - **How:** We extracted and merged all relevant text columns (Title, Location, Skills, Bio, Work History) into a single descriptive "rich text" blob per candidate. We then encoded these using `all-MiniLM-L6-v2` to create 384-dimensional dense vectors and stored them in a FAISS Flat IP (Inner Product) index.
   - **Why:** FAISS allows for lightning-fast sub-millisecond similarity search. Pre-filtering down to the Top 50 candidates guarantees we capture candidates semantically relevant to the query (high recall) without overloading the LLM in the next stage.
2. **Stage 2 (Re-ranking & Reasoning - Ollama Local LLM):**
   - **How:** The top 50 candidates from FAISS are passed to a local instance of `llama3.2` via Ollama. The LLM acts as an expert recruiter; it critically evaluates the candidate's profile against the specific nuances of the user's query and assigns a score out of 10 along with a brief explanation.
   - **Why:** Vector math struggles with negation (e.g., "NOT notebooks") and implied meaning ("job hopper" = short tenures). Passing the shortlist to an LLM solves this by adding a layer of genuine reasoning, while the score provides a deterministic way to re-rank the final Top 20 results (high precision).

**Alternatives Considered:**
- **Elasticsearch/Keyword Search:** Rejected because it fundamentally fails on vague queries and synonyms.
- **Single-Stage LLM Parse:** Rejected because passing 2000 profiles (millions of tokens) to an LLM for each query is far too slow and resource-heavy.
- **Closed APIs (OpenAI/Anthropic):** Rejected specifically to conform to the strict "open-source tools only" constraint, leveraging Ollama locally instead.

---

## 2. Queries with Results
*(To be populated after testing)*

### Query 1: "senior backend engineer, 4+ years, Python and Go, Bangalore"
- **Result 1 (Score 9/10):** *Avery Shaw* - "Avery Shaw has strong backend experience with Python and Go, relevant technical skills such as data structures, machine learning, and database management, and a solid educational background from VIT Bhopal. Their internship experience at PearlThoughts demonstrates their proficiency in building modern frameworks and optimizing AI pipelines."
- **Result 2 (Score 8/10):** *Unidentified Name (Top Match)* - "This candidate strongly matches the INTENT of a Senior Backend Engineer due to their extensive experience in building scalable backend systems, automation solutions using Python, and proficiency in languages such as Go, Python, and TypeScript. They also meet the SPECIFIC CONSTRAINTS by having 4+ years of experience and being based in Bangalore."
- **Result 3 (Score 6/10):** *Unidentified Name (Partial Match)* - "The candidate matches the senior backend engineer constraint as they have a strong academic background in Electronics and Communication Engineering, which can be beneficial for a backend role. However, their specific skills such as Go programming language is not mentioned, hence the moderate score."
- **Result 4 (Score 2/10):** *Unidentified Name (Rejected by LLM)* - "The candidate lacks relevant experience in Python, Go, and sufficient backend engineering skills, failing to meet the specific language requirements and level of expertise specified in the query. Their background is primarily in frontend development and JavaScript."
- **Result 5 (Score 9/10):** *Unidentified Name (Top Match)* - "The candidate has strong backend experience with Python. Go is not explicitly mentioned; however, their proficiency in Python is notable, aligning well with the requirement for a senior backend engineer. Their expertise in databases (MySQL), DevOps (AWS), and security (OAuth2) further supports their candidacy."

### Query 2: "someone who can own our payments infra, has worked at a fintech before"
- **Result 1 (Score 9/10):** *Emerson Hayes* - "Emerson Hayes has extensive experience in fintech, specifically in digital lending and co-lending, which matches the query's requirement for someone who can own payments infra. He also has a strong background in product management, risk management, and regulatory compliance, aligning with the specific constraints."
- **Result 2 (Score 9/10):** *Casey Hayes* - "Casey Hayes has extensive experience in fintech, having worked at Veefin Group for over a year, where he owns the end-to-end product lifecycle for digital lending platforms, aligning with the query's requirement of working at a fintech before."
- **Result 3 (Score 8/10):** *Unidentified Name* - "This candidate has strong experience in payments infrastructure, having designed and implemented end-to-end loan lifecycle workflows at Volt Money, a fintech company. They also have expertise in cloud-based technologies such as AWS and Spring Cloud API Gateway."
- **Result 4 (Score 8/10):** *Cameron Perry* - "Cameron Perry has extensive experience in Fintech, having worked at Cashkaro.com and CredFlow, which aligns with the query's requirement. Additionally, his background in product leadership and strategic verticals meets some of the infrastructure ownership constraints."
- **Result 5 (Score 8/10):** *Alex Reed* - "Alex Reed has strong experience in product management in fintech, with a track record of scaling SMB lending portfolios. Although there is no explicit mention of owning payments infrastructure, his experience in leading teams to deliver regulatory-compliant financial products suggests he could take on such responsibilities."

---

## 3. Where It Breaks

1. **Case 1: "Strict Numerical or Boolean Constraints (e.g. max 8 people team, 2025 batch)"** 
   - **Why it failed:** Text embedding models (like FAISS / MiniLM) struggle inherently with integers and logical boundaries. "Max 8" and "Min 8" have virtually identical cosine similarity representations. While the LLM tries to filter these out in Stage 2, if the numerical constraint isn't prominent in the profile text, both the vector index and LLM can hallucinate or fail.
   - **How to fix:** We need a hybrid search approach. A fast pre-processing LLM node should extract structured metadata from the query (e.g. `{"grad_year": 2025}`) and apply a strict SQL/Pandas hard-filter *before* the vector search.
2. **Case 2: "Semantic Inversions (e.g. Not a job hopper, not just notebooks)"** 
   - **Why it failed:** Dense embeddings match on topic and semantics, not logic. Searching for "not a job hopper" results in FAISS retrieving candidates who explicitly wrote "I was a job hopper" in their bio, because the semantic space for those terms is identical. The LLM re-ranker often catches this and assigns a low score, but the vector search might push genuinely stable candidates out of the top 50 retrieval pool entirely.
   - **How to fix:** LLM Query translation. We can pass the user's query into an LLM first to restructure it from negative to positive phrasing (e.g. "not a job hopper" -> "Long tenure, stayed at one company for 3+ years") before encoding it into a vector.

---

## 4. If I Had a Week
1. **Knowledge Graph & Entity Extraction:** Rather than just storing dense embeddings, I would extract structured entities (Skills, Years of Experience, Companies) during the ETL phase using an LLM or SpaCy. This allows for hybrid search (Vector + strict SQL/Filters like `years_exp > 4`), ensuring hard constraints are never missed.
2. **Fine-Tuned Embeddings:** I would collect click/acceptance data from recruiters using the system and fine-tune the `MiniLM` embedding model specifically on technical recruiting data using Triplet Loss. 
3. **Advanced Async UI / Streaming:** Generating 50 LLM inferences synchronously is slow. I would refactor the UI to stream the Stage-1 FAISS results instantly, then aggressively patch in the LLM's re-ranked positions and reasoning asynchronously via WebSockets so the user doesn't stare at a loading spinner.

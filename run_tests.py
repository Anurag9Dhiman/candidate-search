import search_engine
import json

queries = [
    "senior backend engineer, 4+ years, Python and Go, Bangalore",
    "someone who can own our payments infra, has worked at a fintech before"
]

def run():
    for q in queries:
        print(f"\\n===========================\\nRunning query: {q}")
        results = search_engine.run_search(q)
        print(f"Found {len(results)} results")
        
        with open(f"test_res_{queries.index(q)}.txt", "w") as f:
            for i, r in enumerate(results[:5]):
                name = r.get('Name', 'Unknown Name')
                title = r.get('Title', 'Unknown Title')
                company = r.get('Company', 'Unknown Company')
                
                # Check different casing if empty
                if pd.isna(name) or name == "Unknown Name":
                    name = r.get('name', r.get('Name', 'Unknown'))
                
                f.write(f"- **Result {i+1}:** {name} | {title} @ {company}\\n")
                f.write(f"  - **Score:** {r.get('_llm_score')}\\n")
                f.write(f"  - **LLM Reasoning:** {r.get('_explanation')}\\n\\n")
        print(f"Saved test_res_{queries.index(q)}.txt")

if __name__ == "__main__":
    import pandas as pd
    run()

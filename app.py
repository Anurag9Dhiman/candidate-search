import streamlit as st
import search_engine

st.set_page_config(page_title="Candidate Semantic Search", layout="wide")

st.title("Semantic Candidate Search (Local Open Source)")

query = st.text_input("Enter your natural language query (e.g., 'Senior backend engineer, 4+ years, Python')")

if st.button("Search") and query:
    with st.spinner("Searching and reasoning..."):
        try:
            results = search_engine.run_search(query)
            
            if not results:
                st.warning("No results found.")
            else:
                st.success(f"Found Top {len(results)} results.")
                
                for i, r in enumerate(results):
                    st.markdown("---")
                    st.subheader(f"#{i+1}: {r.get('name', r.get('Name', 'Unknown Candidate'))} - {r.get('current title', r.get('Title', ''))}")
                    
                    st.markdown(f"**LLM Reason:** *{r.get('_explanation')}*")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Relevance Score:** {r.get('_llm_score')}/10")
                        st.markdown(f"**Company:** {r.get('company', r.get('Company', 'N/A'))}")
                        st.markdown(f"**Location:** {r.get('location', r.get('Location', 'N/A'))}")
                    with col2:
                        st.markdown(f"**Skills:** {r.get('skills', r.get('Skills', 'N/A'))}")
                        
                    with st.expander("Full Profile"):
                        st.text(r.get('text_profile', ''))
                        
        except Exception as e:
            st.error(f"Error during search: {e}")

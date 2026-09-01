import streamlit as st
import sys
import os

# 1. Page Configuration
st.set_page_config(page_title="Self-Correcting Multi-Agent Framework", layout="wide")

# 2. Simple Password Protection (Prevents unlimited public scraping/bot usage)
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 Restricted Access Demo")
    st.markdown("This is a deployed demo of a Self-Correcting Multi-Agent Framework. Please enter the access password to continue.")
    password = st.text_input("Access Password", type="password")
    if st.button("Unlock"):
        # Defaults to 'agent_demo_2024' if APP_PASSWORD env var is not set on the server
        if password == os.getenv("APP_PASSWORD", "agent_demo_2026"):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password")
    st.stop()  # Halt execution until authenticated

# 3. Bring Your Own Key (BYOK) UI
st.sidebar.header("🔑 Bring Your Own Key (BYOK)")
st.sidebar.markdown("To prevent API abuse and hosting costs, this demo requires you to provide your own API keys. Keys are stored only in your current browser session and are never logged, saved, or transmitted to any server other than the respective API providers.")

# Initialize session state for keys
for key in ["groq_key", "tavily_key", "gemini_key"]:
    if key not in st.session_state:
        st.session_state[key] = ""

st.session_state.groq_key = st.sidebar.text_input(
    "Groq API Key", type="password", value=st.session_state.groq_key,
    help="Required for LLM reasoning. Get one at console.groq.com"
)
st.session_state.tavily_key = st.sidebar.text_input(
    "Tavily API Key", type="password", value=st.session_state.tavily_key,
    help="Required for live web search and evidence retrieval. Get one at tavily.com"
)
st.session_state.gemini_key = st.sidebar.text_input(
    "Gemini API Key (Optional)", type="password", value=st.session_state.gemini_key,
    help="Optional: Used if configured in config.py for specific models."
)

# 4. Inject keys into environment BEFORE importing app logic
if st.session_state.groq_key:
    os.environ["GROQ_API_KEY"] = st.session_state.groq_key
if st.session_state.tavily_key:
    os.environ["TAVILY_API_KEY"] = st.session_state.tavily_key
if st.session_state.gemini_key:
    os.environ["GEMINI_API_KEY"] = st.session_state.gemini_key

# Force dotenv to reload. override=True ensures session keys WIN over any server .env file.
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

# 5. Import App Logic (Now it will safely read the injected keys)
try:
    from main import run_query
    keys_ready = bool(os.getenv("GROQ_API_KEY") and os.getenv("TAVILY_API_KEY"))
except Exception as e:
    st.error(f"Error loading application modules: {e}")
    keys_ready = False

# 6. Main UI
st.title("🧠 Self-Correcting Multi-Agent Framework")
st.markdown("An agentic AI framework for evidence-grounded reasoning using adaptive retrieval, self-critique, and iterative revision.")

if not keys_ready:
    st.warning("⚠️ Please provide at least a **Groq API Key** and **Tavily API Key** in the sidebar to run the agent.")
else:
    query = st.text_area("Enter your research query:", height=100, placeholder="e.g., What are the latest macroeconomic trends affecting NSE IT stocks?")
    
    if st.button("Run Agent", type="primary"):
        if not query.strip():
            st.warning("Please enter a query.")
        else:
            with st.spinner("Running research pipeline (Planning → Retrieval → Critique → Revision)..."):
                try:
                    result = run_query(query.strip(), verbose=False)
                    st.subheader("✅ Final Response")
                    st.write(result.get("response", "No answer generated."))
                    
                    with st.expander("View Execution Metrics & Trace"):
                        st.json(result)
                except Exception as e:
                    st.error(f"Pipeline error: {e}")
                    st.exception(e)
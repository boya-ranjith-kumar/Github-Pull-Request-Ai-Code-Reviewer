import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="AI Code Reviewer",
    layout="centered",
)

# Title 
st.title("GitHub Pull Request AI Code Reviewer")
st.markdown("Paste a **GitHub Pull Request URL** and get instant AI-powered feedback.")
st.divider()

# User input
pr_url = st.text_input(
    "GitHub PR URL",
    placeholder="Paste your PR link here",
)

# Click Button
review_btn = st.button("Review PR", use_container_width=True, type="primary")

# Calling backend
if review_btn:
    # if user do not enter anything
    if not pr_url.strip():
        st.warning("Please enter a PR URL.")
    else:
        with st.spinner("Fetching PR and running AI review..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/review",
                    json={"pr_url": pr_url},
                    timeout=60, # time limit 60 sec to fetch
                )
                # if we get result successfully, print overall result in structured format
                if response.status_code == 200:
                    data = response.json()

                    st.success("Review complete!")
                    st.markdown(f"**PR Name:** {data['title']}")
                    st.markdown(f"**Author:** `{data['author']}`")
                    st.divider()
                    st.markdown(data["review"])

                # raise an error if something goes wrong at LLM 
                else:
                    st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
            
            # raise an error if backend interrupts
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to backend. Make sure FastAPI is running on port 8000.")
            except Exception as e:
                st.error(f"Something went wrong: {e}")


with st.sidebar:
    st.header("How it works :")
    st.markdown("""
1. Enter a public GitHub PR URL
2. Backend fetches the diff via GitHub API
3. LangChain sends it to DeepSeek
4. Structured review is returned here
---
**Tech Stack :**
- LangChain
- FastAPI
- Streamlit
- DeepSeek
- GitHub API
    """)


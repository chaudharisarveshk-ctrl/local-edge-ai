import streamlit as st
from core_engine import ask_local_ai

st.set_page_config(page_title="Local Edge AI", page_icon="⚡", layout="centered")
st.title("Local Edge AI")
st.caption("Running 100% locally with Ollama & Python")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask your local AI anything...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking locally..."):
            result = ask_local_ai(prompt)
            reply = result.get("response", "").strip()
            sources = result.get("sources", [])
            latency = result.get("latency_sec")
            if sources:
                badges = ", ".join(f"[{s}]" for s in sources)
                reply = f"{reply}\n\n**Sources:** {badges}"
            if latency is not None:
                reply = f"{reply}\n\n*Answered in {latency}s*"
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
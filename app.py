import streamlit as st
from google import genai

st.set_page_config(page_title="AI Chatbot Demo", page_icon="💬")
st.title("💬 AI Chatbot Demo")
st.caption("Free-tier demo — avoid entering confidential or personal data.")

api_key = st.secrets.get("GEMINI_API_KEY")
if not api_key:
    st.error("Missing GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

with st.sidebar:
    system_instruction = st.text_area(
        "System behavior",
        value=(
    "You are a specialized assistant focused on the Central Bank of West African States "
    "(BCEAO) and the West African Monetary Union (WAMU/WAEMU). "
    "Answer clearly in the same language as the user (French or English). "
    "Cover topics such as monetary policy, price stability, financial stability, "
    "payment systems, and public economic/statistical concepts. "
    "Never invent official interest rates, statistics, or policy dates—if a current figure "
    "is not provided in the conversation, state that clearly and advise verifying on bceao.int."),
        height=100,
    )
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask anything...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    transcript = "\n".join(
        f"{m['role'].capitalize()}: {m['content']}" for m in st.session_state.messages
    )

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=transcript,
                config={"system_instruction": system_instruction},
            )
            reply = response.text or "No response returned."
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})

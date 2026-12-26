import streamlit as st
from google import genai

# --- Language & UI copy ---
COPY = {
    "Français": {
        "page_title": "Assistant IA — BCEAO & UEMOA",
        "title": "🏦 Assistant IA — BCEAO & UEMOA",
        "caption": (
            "Posez vos questions sur la politique monétaire, la stabilité financière, "
            "les systèmes de paiement et les données publiques de la BCEAO/UEMOA. "
            "*(Démo indépendante gratuite — ne saisissez pas de données confidentielles.)*"
        ),
        "input_placeholder": "Posez une question sur la BCEAO ou l'UEMOA...",
        "thinking": "Réflexion en cours...",
        "clear_btn": "Effacer la conversation",
        "system_label": "Comportement de l'assistant",
        "default_system": (
            "Tu es un assistant spécialisé sur la Banque Centrale des États de l'Afrique "
            "de l'Ouest (BCEAO) et l'Union Monétaire Ouest-Africaine (UMOA/UEMOA). "
            "Réponds clairement en français. Couvre la politique monétaire, la stabilité "
            "des prix, la stabilité financière, les systèmes de paiement et les données "
            "économiques publiques. N'invente jamais de taux directeurs, statistiques ou "
            "dates officielles : si une donnée récente n'est pas fournie, dis-le clairement "
            "et invite à vérifier sur bceao.int."
        ),
        "about_title": "À propos",
        "about_text": (
            "Projet de portfolio indépendant utilisant Streamlit et Gemini. "
            "Ce n'est pas un outil officiel de la BCEAO."
        ),
        "missing_key": "Clé GEMINI_API_KEY manquante dans les Secrets Streamlit.",
        "empty_reply": "Aucune réponse reçue.",
    },
    "English": {
        "page_title": "BCEAO & WAEMU AI Assistant",
        "title": "🏦 BCEAO & WAEMU AI Assistant",
        "caption": (
            "Ask questions about BCEAO/WAEMU monetary policy, financial stability, "
            "payment systems, and public economic data. "
            "*(Independent free-tier demo — avoid entering confidential data.)*"
        ),
        "input_placeholder": "Ask a question about BCEAO or WAEMU...",
        "thinking": "Thinking...",
        "clear_btn": "Clear chat",
        "system_label": "System behavior",
        "default_system": (
            "You are a specialized assistant focused on the Central Bank of West African "
            "States (BCEAO) and the West African Monetary Union (WAMU/WAEMU). "
            "Answer clearly in English. Cover monetary policy, price stability, financial "
            "stability, payment systems, and public economic/statistical concepts. "
            "Never invent official interest rates, statistics, or policy dates—if a "
            "current figure is not provided, state that clearly and advise verifying on bceao.int."
        ),
        "about_title": "About",
        "about_text": (
            "Independent portfolio demo built with Streamlit and Gemini. "
            "Not an official BCEAO tool."
        ),
        "missing_key": "Missing GEMINI_API_KEY in Streamlit Secrets.",
        "empty_reply": "No response returned.",
    },
}

st.set_page_config(
    page_title="BCEAO & WAEMU AI Assistant | Assistant IA",
    page_icon="🏦",
    layout="centered",
)

# --- Sidebar: Language toggle & controls ---
with st.sidebar:
    lang = st.radio(
        "Langue / Language",
        options=["Français", "English"],
        index=0,
        horizontal=True,
    )
    t = COPY[lang]

    system_instruction = st.text_area(
        t["system_label"],
        value=t["default_system"],
        height=160,
        key=f"system_prompt_{lang}",
    )

    if st.button(t["clear_btn"], use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader(t["about_title"])
    st.caption(t["about_text"])

# --- Main header ---
st.title(t["title"])
st.markdown(t["caption"])

# --- API client ---
api_key = st.secrets.get("GEMINI_API_KEY")
if not api_key:
    st.error(t["missing_key"])
    st.stop()

client = genai.Client(api_key=api_key)

# --- Conversation state ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Chat input ---
prompt = st.chat_input(t["input_placeholder"])
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    transcript = "\n".join(
        f"{m['role'].capitalize()}: {m['content']}" for m in st.session_state.messages
    )

    with st.chat_message("assistant"):
        with st.spinner(t["thinking"]):
            response = client.models.generate_content(
               model="gemini-3.5-flash-lite",
                contents=transcript,
                config={"system_instruction": system_instruction},
            )
            reply = response.text or t["empty_reply"]
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})

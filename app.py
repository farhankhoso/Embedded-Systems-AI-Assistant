import os
os.environ["TRANSFORMERS_VERBOSITY"] = "error"

import streamlit as st
from dotenv import load_dotenv
from rag_chain import build_chain

load_dotenv()

SAMPLE_QUESTIONS = [
    "Why is my Arduino not powering on?",
    "LED is connected but not blinking, what's wrong?",
    "ADC readings look incorrect and unstable",
    "Sensor always returns 0 even after wiring it correctly",
    "ESP32 won’t connect to WiFi network",
    "I2C device is not showing up in scan",
    "No output is showing in Serial Monitor",
    "Board keeps resetting randomly during execution"
]

st.set_page_config(
    page_title="Electronics Support Chat",
    page_icon="📡",
    layout="centered",
)

@st.cache_resource
def get_chain():
    return build_chain()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Embedded Debug Assistant")
    st.caption("Powered by RAG · Qwen3-32B on Groq")
    st.divider()

    st.markdown("**Sample questions**")
    st.caption("Click one to send it instantly.")
    for q in SAMPLE_QUESTIONS:
        if st.button(q, use_container_width=True):
            st.session_state.pending_question = q

    st.divider()
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []

# ── Main ──────────────────────────────────────────────────────────────────
# 
# 
# ───
st.title("Embedded Systems AI Assistant")
st.caption("Get help with hardware issues, embedded programming, communication protocols, and real-world debugging.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Resolve question from chat input or sidebar button click
question = st.chat_input("Describe your issue…")
if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        chain = get_chain()
        response = st.write_stream(chain.stream(question))

    st.session_state.messages.append({"role": "assistant", "content": response})

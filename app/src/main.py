#!/usr/bin/env python3
"""
ABC Support Pro - Aïda
Interface principale
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
from app.src.assistant import ABCAssistant
from app.src.config import ASSISTANT_NAME, ASSISTANT_FULL_NAME, MODEL_CHAT

st.set_page_config(
    page_title=f"{ASSISTANT_NAME} - ABC Support",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={'Get Help': None, 'Report a bug': None, 'About': None}
)

@st.cache_resource
def get_assistant():
    return ABCAssistant()

assistant = get_assistant()

st.markdown("""
<style>
    .st-emotion-cache-1kyxreq, .st-emotion-cache-1v0mbdj,
    .st-emotion-cache-1r6slb0, .st-emotion-cache-1o1egmm,
    header { display: none !important; }
    
    .stApp { background: #0d1117 !important; }
    .stAppViewContainer { background: #0d1117 !important; }
    .main .block-container { 
        padding-top: 1.5rem !important; 
        max-width: 820px !important; 
        margin: 0 auto !important; 
    }
    
    .main-header {
        padding: 1rem 1.5rem !important;
        text-align: center !important;
        background: linear-gradient(135deg, #1a2332 0%, #1c2838 100%) !important;
        border: 1px solid #2a3344 !important;
        border-radius: 12px !important;
        margin-bottom: 1.5rem !important;
    }
    .main-header h1 {
        font-size: 1.5rem !important;
        font-weight: 700 !important;
        color: #e6edf3 !important;
        margin: 0 !important;
    }
    .main-header h1 .highlight {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
    }
    .main-header .subtitle {
        font-size: 0.6rem !important;
        color: #8b949e !important;
    }
    .main-header .badge {
        display: inline-block !important;
        background: #1c2333 !important;
        border: 1px solid #2a3344 !important;
        color: #8b949e !important;
        font-size: 0.45rem !important;
        padding: 0.1rem 0.5rem !important;
        border-radius: 10px !important;
        margin-top: 0.15rem !important;
    }
    
    .chat-message {
        padding: 0.8rem 1.2rem !important;
        border-radius: 12px !important;
        margin-bottom: 0.6rem !important;
        font-size: 0.85rem !important;
        line-height: 1.6 !important;
        max-width: 80% !important;
        animation: fadeIn 0.3s ease !important;
        clear: both !important;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(15px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background: linear-gradient(135deg, #2d1b69 0%, #1a0f3a 100%) !important;
        color: #e6edf3 !important;
        float: right !important;
        margin-left: auto !important;
        margin-right: 0 !important;
        border: 1px solid #3d2a7a !important;
        border-bottom-right-radius: 4px !important;
    }
    .assistant-message {
        background: linear-gradient(135deg, #1c2838 0%, #1a2332 100%) !important;
        color: #e6edf3 !important;
        float: left !important;
        margin-left: 0 !important;
        margin-right: auto !important;
        border: 1px solid #2a3344 !important;
        border-bottom-left-radius: 4px !important;
    }
    .message-role {
        font-size: 0.55rem !important;
        font-weight: 600 !important;
        margin-bottom: 0.2rem !important;
        text-transform: uppercase !important;
        opacity: 0.6 !important;
    }
    .assistant-message .message-role { color: #8b949e !important; }
    
    .stChatInput {
        border-radius: 14px !important;
        border: 2px solid #21262d !important;
        padding: 0.6rem 1.2rem !important;
        font-size: 0.85rem !important;
        background: #161b22 !important;
        color: #e6edf3 !important;
    }
    .stChatInput:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102,126,234,0.1) !important;
    }
    
    .footer {
        text-align: center !important;
        color: #8b949e !important;
        font-size: 0.65rem !important;
        padding: 1rem 0 !important;
        margin-top: 1.5rem !important;
        border-top: 1px solid #21262d !important;
    }
    .footer span { color: #667eea !important; font-weight: 600 !important; }
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="main-header">
    <h1>🤖 <span class="highlight">{ASSISTANT_NAME}</span></h1>
    <div class="subtitle">{ASSISTANT_FULL_NAME}</div>
    <div>
        <span class="badge">⚡ {MODEL_CHAT} · 100% Local</span>
    </div>
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": f"Bonjour ! Je suis {ASSISTANT_NAME}. Comment puis-je vous aider ?"}
    ]

for message in st.session_state.messages:
    role = message["role"]
    content = message["content"]
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <div class="message-role">👤 Vous</div>
            {content}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <div class="message-role">🤖 {ASSISTANT_NAME}</div>
            {content}
        </div>
        """, unsafe_allow_html=True)

if prompt := st.chat_input("💬 Posez votre question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.spinner(f"{ASSISTANT_NAME} réfléchit..."):
        result = assistant.chat(prompt, use_rag=True)
        response = result["response"] if result["success"] else result["response"]
        st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

st.markdown("""
<div class="footer">
    ✨ <span>Aïda</span> · ABC Communications · 2026<br>
    <span style="font-size: 0.6rem; color: #484f58;">🔒 100% local · Aucune donnée n'est envoyée</span>
</div>
""", unsafe_allow_html=True)

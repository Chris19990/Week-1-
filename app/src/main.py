#!/usr/bin/env python3
"""
ABC Support Pro - Aïda
Interface avec scroll automatique
"""

import sys
import os
import time
from pathlib import Path
from datetime import datetime

# Ajouter le chemin du projet
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
from app.src.assistant import ABCAssistant
from app.src.config import ASSISTANT_NAME, ASSISTANT_FULL_NAME, MODEL_CHAT

# ============================================================
# CONFIGURATION DE LA PAGE
# ============================================================
st.set_page_config(
    page_title=f"{ASSISTANT_NAME} - ABC Support",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# INITIALISATION
# ============================================================
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'processing' not in st.session_state:
    st.session_state.processing = False

if 'scroll_to_bottom' not in st.session_state:
    st.session_state.scroll_to_bottom = False

@st.cache_resource
def get_assistant():
    return ABCAssistant()

assistant = get_assistant()

# ============================================================
# CATÉGORIES (compactes)
# ============================================================
CATEGORIES = [
    {"icon": "📱", "label": "Forfaits", "question": "Quels sont les forfaits disponibles ?"},
    {"icon": "💳", "label": "Paiement", "question": "Comment payer ma facture ?"},
    {"icon": "📞", "label": "Support", "question": "Contacter le service client"},
    {"icon": "🎁", "label": "Promos", "question": "Y a-t-il des promotions ?"},
    {"icon": "🔧", "label": "Dépannage", "question": "Mon internet est lent, que faire ?"},
    {"icon": "📋", "label": "Procédures", "question": "Comment changer mon forfait ?"},
    {"icon": "🤝", "label": "Partenaires", "question": "Qui sont vos partenaires ?"},
    {"icon": "🌍", "label": "International", "question": "Quelles sont les options internationales ?"},
]

# ============================================================
# CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * { margin: 0; padding: 0; box-sizing: border-box; }
    .stApp { font-family: 'Inter', sans-serif; background: #f7f7f8; }
    .block-container { padding-top: 0 !important; padding-bottom: 0 !important; max-width: 100% !important; }
    .stApp > header { display: none !important; }
    
    /* === SIDEBAR COMPACTE === */
    .st-emotion-cache-1d391kg {
        background: #ffffff !important;
        border-right: 1px solid #eaeef2 !important;
        padding: 0 !important;
        overflow: hidden !important;
        max-height: 100vh !important;
        display: flex !important;
        flex-direction: column !important;
    }
    .st-emotion-cache-1d391kg > div {
        overflow: hidden !important;
    }
    
    .sidebar-logo {
        text-align: center;
        padding: 12px 10px 8px 10px;
        border-bottom: 1px solid #eaeef2;
        flex-shrink: 0;
    }
    .sidebar-logo .emoji { font-size: 2.2rem; display: block; margin-bottom: 2px; }
    .sidebar-logo .name { font-size: 1.2rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .sidebar-logo .sub { font-size: 0.5rem; color: #5a5a5a; margin-top: 1px; }
    
    .sidebar-section {
        padding: 6px 12px 4px 12px;
        flex-shrink: 0;
    }
    .sidebar-section .label {
        font-size: 0.5rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #9aa0a8;
        margin-bottom: 4px;
    }
    
    .sidebar-divider {
        border: none;
        border-top: 1px solid #eaeef2;
        margin: 2px 12px;
        flex-shrink: 0;
    }
    
    .sidebar-footer {
        text-align: center;
        font-size: 0.45rem;
        color: #b0b5bd;
        padding: 4px 10px;
        border-top: 1px solid #eaeef2;
        margin-top: auto;
        flex-shrink: 0;
    }
    
    /* === CATEGORIES COMPACTES === */
    .category-item {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 4px 10px;
        border-radius: 6px;
        border: 1px solid #eaeef2;
        background: #ffffff;
        cursor: pointer;
        transition: all 0.15s ease;
        margin-bottom: 3px;
        font-size: 0.7rem;
        color: #1a1a1a;
        font-family: 'Inter', sans-serif;
        width: 100%;
        text-align: left;
    }
    .category-item:hover {
        background: #f0f0f5;
        border-color: #667eea;
        transform: translateX(3px);
    }
    .category-item .icon { font-size: 0.8rem; flex-shrink: 0; }
    .category-item .label { flex: 1; font-size: 0.7rem; }
    
    /* === BUTTON NOUVELLE CONVERSATION === */
    .stButton > button {
        font-size: 0.75rem !important;
        padding: 4px 10px !important;
        border-radius: 6px !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        width: 100% !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 12px rgba(102,126,234,0.3);
    }
    
    /* === HEADER === */
    .header { display: flex; align-items: center; justify-content: space-between; padding: 10px 24px; border-bottom: 1px solid #eaeef2; background: #ffffff; flex-shrink: 0; z-index: 10; }
    .header-logo { font-size: 1rem; font-weight: 600; color: #1a1a1a; display: flex; align-items: center; gap: 8px; }
    .header-logo .highlight { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .header-status { display: flex; align-items: center; gap: 6px; font-size: 0.6rem; color: #5a5a5a; background: #f5f6f8; padding: 3px 10px; border-radius: 50px; }
    .header-status .dot { width: 5px; height: 5px; border-radius: 50%; background: #10a37f; animation: pulse-dot 2s ease-in-out infinite; }
    @keyframes pulse-dot { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
    
    /* === CHAT - SCROLL AUTOMATIQUE === */
    .chat-scroll-container {
        flex: 1;
        overflow-y: auto;
        padding: 16px 16px 8px 16px;
        background: #f7f7f8;
        min-height: 0;
        scroll-behavior: smooth;
    }
    .chat-scroll-container::-webkit-scrollbar { width: 4px; }
    .chat-scroll-container::-webkit-scrollbar-track { background: transparent; }
    .chat-scroll-container::-webkit-scrollbar-thumb { background: #d0d5dd; border-radius: 10px; }
    
    /* === MESSAGES === */
    .message-wrapper {
        display: flex;
        padding: 8px 0;
        animation: fade-in 0.3s ease;
        max-width: 820px;
        margin: 0 auto;
        padding: 8px 20px;
    }
    @keyframes fade-in { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
    
    .message-wrapper.user { justify-content: flex-end; }
    .message-wrapper.user .message-avatar { order: 2; margin-right: 0; margin-left: 10px; }
    .message-wrapper.user .message-content { order: 1; text-align: right; }
    .message-wrapper.user .message-bubble { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #ffffff; border-bottom-right-radius: 4px; border-bottom-left-radius: 10px; }
    .message-wrapper.user .message-bubble .text { color: #ffffff; }
    .message-wrapper.user .sender { color: #764ba2; text-align: right; }
    
    .message-wrapper.assistant { justify-content: flex-start; }
    .message-wrapper.assistant .message-avatar { order: 0; margin-right: 10px; margin-left: 0; }
    .message-wrapper.assistant .message-content { order: 1; text-align: left; }
    .message-wrapper.assistant .message-bubble { background: #ffffff; color: #1a1a1a; border: 1px solid #eaeef2; border-bottom-left-radius: 4px; border-bottom-right-radius: 10px; box-shadow: 0 1px 6px rgba(0,0,0,0.04); }
    .message-wrapper.assistant .sender { color: #667eea; text-align: left; }
    
    .message-avatar { width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 0.9rem; flex-shrink: 0; margin-top: 2px; }
    .message-avatar.user { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
    .message-avatar.assistant { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
    
    .message-bubble { padding: 10px 14px; border-radius: 10px; display: inline-block; max-width: 85%; word-wrap: break-word; }
    .message-content { flex: 1; min-width: 0; }
    .message-content .sender { font-size: 0.6rem; font-weight: 600; margin-bottom: 2px; letter-spacing: 0.3px; }
    .message-content .text { font-size: 0.88rem; line-height: 1.6; color: #1a1a1a; white-space: pre-wrap; word-wrap: break-word; }
    .message-content .timestamp { font-size: 0.5rem; color: #b0b5bd; margin-top: 3px; display: block; }
    
    /* === WELCOME === */
    .welcome-container { max-width: 820px; margin: 30px auto 15px auto; padding: 0 20px; text-align: center; }
    .welcome-icon { font-size: 3rem; display: block; margin-bottom: 12px; }
    .welcome-title { font-size: 1.4rem; font-weight: 700; color: #1a1a1a; margin-bottom: 6px; }
    .welcome-title .highlight { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .welcome-subtitle { font-size: 0.85rem; color: #5a5a5a; font-weight: 400; max-width: 500px; margin: 0 auto 15px auto; line-height: 1.5; }
    
    /* === INPUT === */
    .input-fixed { flex-shrink: 0; border-top: 1px solid #eaeef2; padding: 12px 20px 16px 20px; background: #ffffff; position: sticky; bottom: 0; z-index: 10; }
    .input-wrapper { max-width: 820px; margin: 0 auto; display: flex; align-items: center; gap: 8px; background: #f5f6f8; border-radius: 12px; padding: 4px 4px 4px 14px; border: 1px solid #eaeef2; transition: all 0.2s ease; }
    .input-wrapper:focus-within { border-color: #667eea; box-shadow: 0 0 0 3px rgba(102,126,234,0.12); background: #ffffff; }
    .input-wrapper .stChatInput { flex: 1; margin: 0; padding: 0; }
    .input-wrapper .stChatInput > div { margin: 0; padding: 0; }
    .input-wrapper .stChatInput input { border: none !important; outline: none !important; background: transparent !important; padding: 8px 0 !important; font-size: 0.85rem !important; font-family: 'Inter', sans-serif !important; color: #1a1a1a !important; box-shadow: none !important; height: auto !important; }
    .input-wrapper .stChatInput input::placeholder { color: #9aa0a8; font-weight: 400; }
    .input-footer { max-width: 820px; margin: 6px auto 0 auto; text-align: center; font-size: 0.6rem; color: #b0b5bd; }
    
    /* === SCROLL INDICATOR === */
    .scroll-anchor {
        height: 1px;
        width: 100%;
        visibility: hidden;
    }
    
    /* === RESPONSIVE === */
    @media (max-width: 768px) {
        .header { padding: 8px 16px; }
        .header-logo { font-size: 0.9rem; }
        .message-wrapper { padding: 6px 12px; }
        .message-avatar { width: 26px; height: 26px; font-size: 0.8rem; }
        .message-bubble { padding: 8px 12px; }
        .message-content .text { font-size: 0.82rem; line-height: 1.5; }
        .input-fixed { padding: 10px 14px 14px 14px; }
        .input-wrapper { padding: 3px 3px 3px 10px; }
        .sidebar-logo .emoji { font-size: 1.8rem; }
        .sidebar-logo .name { font-size: 1rem; }
        .category-item { font-size: 0.6rem; padding: 3px 8px; }
        .category-item .icon { font-size: 0.7rem; }
        .welcome-title { font-size: 1.2rem; }
        .welcome-icon { font-size: 2.5rem; }
    }
    @media (max-width: 480px) {
        .header-right .header-status { display: none; }
        .message-wrapper { padding: 4px 8px; }
        .message-avatar { width: 22px; height: 22px; font-size: 0.65rem; }
        .message-avatar.user { margin-left: 6px; }
        .message-avatar.assistant { margin-right: 6px; }
        .message-bubble { padding: 6px 10px; }
        .message-content .text { font-size: 0.78rem; }
        .sidebar-logo .emoji { font-size: 1.5rem; }
        .sidebar-logo .name { font-size: 0.85rem; }
        .category-item { font-size: 0.55rem; padding: 2px 6px; }
        .category-item .icon { font-size: 0.6rem; }
        .stButton > button { font-size: 0.65rem !important; padding: 3px 8px !important; }
    }
</style>

<!-- JavaScript pour le scroll automatique -->
<script>
    function scrollToBottom() {
        const container = document.querySelector('.chat-scroll-container');
        if (container) {
            container.scrollTop = container.scrollHeight;
        }
    }
    
    // Observer les changements dans le conteneur
    const observer = new MutationObserver(function() {
        scrollToBottom();
    });
    
    document.addEventListener('DOMContentLoaded', function() {
        const container = document.querySelector('.chat-scroll-container');
        if (container) {
            observer.observe(container, {
                childList: true,
                subtree: true,
                attributes: false
            });
            scrollToBottom();
        }
    });
    
    // Scroll après chaque mise à jour
    setTimeout(scrollToBottom, 100);
    setTimeout(scrollToBottom, 300);
</script>
""", unsafe_allow_html=True)

# ============================================================
# SIDEBAR COMPACTE
# ============================================================
with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-logo">
        <span class="emoji">✨</span>
        <div class="name">{ASSISTANT_NAME}</div>
        <div class="sub">{ASSISTANT_FULL_NAME}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    if st.button("➕ Nouvelle conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.processing = False
        assistant.clear_memory()
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
    
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="label">📋 Questions fréquentes</div>', unsafe_allow_html=True)
    
    cols = st.columns(2)
    for i, cat in enumerate(CATEGORIES):
        with cols[i % 2]:
            if st.button(f"{cat['icon']} {cat['label']}", key=f"cat_{cat['label']}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": cat['question']})
                st.session_state.processing = True
                st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="sidebar-footer">
        🔒 100% Local · v1.0<br>
        {MODEL_CHAT}
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# HEADER
# ============================================================
st.markdown(f"""
<div class="header">
    <div class="header-left">
        <div class="header-logo">
            <span class="icon">✨</span>
            <span class="highlight">{ASSISTANT_NAME}</span>
        </div>
    </div>
    <div class="header-right">
        <div class="header-status">
            <span class="dot"></span>
            En ligne
            <span style="opacity:0.3;margin:0 4px;">|</span>
            {MODEL_CHAT}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# CHAT
# ============================================================
st.markdown('<div class="chat-scroll-container" id="chat-scroll">', unsafe_allow_html=True)

if len(st.session_state.messages) == 0:
    st.markdown(f"""
    <div class="welcome-container">
        <span class="welcome-icon">✨</span>
        <div class="welcome-title">Comment puis-je vous aider ?</div>
        <div class="welcome-subtitle">
            Je suis <span class="highlight">{ASSISTANT_NAME}</span>, votre assistante virtuelle.
        </div>
    </div>
    """, unsafe_allow_html=True)

for msg in st.session_state.messages:
    is_user = msg["role"] == "user"
    role_class = "user" if is_user else "assistant"
    avatar = "👤" if is_user else "✨"
    sender = "Vous" if is_user else ASSISTANT_NAME
    timestamp = datetime.now().strftime("%H:%M")
    
    st.markdown(f"""
    <div class="message-wrapper {role_class}">
        <div class="message-avatar {role_class}">{avatar}</div>
        <div class="message-content">
            <div class="sender">{sender}</div>
            <div class="message-bubble">
                <div class="text">{msg["content"]}</div>
            </div>
            <span class="timestamp">{timestamp}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Ancre pour le scroll automatique
st.markdown('<div class="scroll-anchor" id="scroll-anchor"></div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# INPUT
# ============================================================
st.markdown('<div class="input-fixed">', unsafe_allow_html=True)

st.markdown("""
<div class="input-wrapper">
""", unsafe_allow_html=True)

prompt = st.chat_input("Posez votre question...", key="chat_input", disabled=st.session_state.processing)

st.markdown("""
</div>
<div class="input-footer">
    Aïda peut faire des erreurs. Vérifiez les informations importantes.
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# TRAITEMENT AVEC SCROLL
# ============================================================
if prompt and not st.session_state.processing:
    st.session_state.processing = True
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.scroll_to_bottom = True
    st.rerun()

if st.session_state.processing and len(st.session_state.messages) > 0:
    last_message = st.session_state.messages[-1]
    if last_message["role"] == "user":
        query = last_message["content"]
        
        with st.spinner(f"{ASSISTANT_NAME} réfléchit..."):
            result = assistant.chat(query, use_rag=True)
            response = result["response"] if result["success"] else result["response"]
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.session_state.processing = False
        st.session_state.scroll_to_bottom = True
        st.rerun()

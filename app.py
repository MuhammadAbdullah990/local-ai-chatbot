import streamlit as st
import requests
import json
import uuid

st.set_page_config(page_title="Local AI Chatbot", layout="wide")

# ---------- State init ----------
if "chats" not in st.session_state:
    st.session_state.chats = {}          # {chat_id: {"title": str, "messages": [...]}}
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None
if "generating" not in st.session_state:
    st.session_state.generating = False

def new_chat():
    chat_id = str(uuid.uuid4())
    st.session_state.chats[chat_id] = {"title": "New Chat", "messages": []}
    st.session_state.current_chat_id = chat_id
    st.session_state.generating = False

# Create a first chat if none exist
if not st.session_state.chats:
    new_chat()

# ---------- Sidebar ----------
with st.sidebar:
    st.title("💬 Chats")
    model = st.selectbox("Model", ["llama3.2", "llama3.2:1b"])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🆕 New Chat", use_container_width=True):
            new_chat()
            st.rerun()
    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            current_chat = st.session_state.chats[st.session_state.current_chat_id]
            current_chat["messages"] = []
            current_chat["title"] = "New Chat"
            st.session_state.generating = False
            st.rerun()

    st.markdown("---")

    # List past chats, most recent first
    for chat_id in reversed(list(st.session_state.chats.keys())):
        chat = st.session_state.chats[chat_id]
        label = chat["title"]
        is_active = chat_id == st.session_state.current_chat_id
        if st.button(label, key=f"select_{chat_id}", use_container_width=True,
                     type="primary" if is_active else "secondary"):
            st.session_state.current_chat_id = chat_id
            st.session_state.generating = False
            st.rerun()

# ---------- Main chat area ----------
current_chat = st.session_state.chats[st.session_state.current_chat_id]
st.title("🤖 Local AI Chatbot")

for msg in current_chat["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"] if msg["content"] else "*stopped*")

user_input = st.chat_input("Type your message...")

if user_input:
    current_chat["messages"].append({"role": "user", "content": user_input})
    # Auto-title the chat from the first message
    if current_chat["title"] == "New Chat":
        current_chat["title"] = user_input[:30] + ("..." if len(user_input) > 30 else "")
    st.session_state.generating = True
    st.rerun()

# ---------- Generation phase ----------
if st.session_state.generating:
    stop_placeholder = st.empty()
    if stop_placeholder.button("⏹ Stop"):
        st.session_state.generating = False
        st.rerun()

    with st.chat_message("assistant"):
        response_placeholder = st.empty()

        # Save a placeholder message NOW, before streaming starts,
        # so partial content survives even if interrupted
        current_chat["messages"].append({"role": "assistant", "content": ""})
        msg_index = len(current_chat["messages"]) - 1

        with st.spinner("Thinking..."):
            r = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": model,
                    "messages": [
                        {"role": m["role"], "content": m["content"]}
                        for m in current_chat["messages"][:-1]  # exclude the empty placeholder
                    ],
                    "stream": True
                },
                stream=True
            )
            for line in r.iter_lines():
                if not st.session_state.generating:
                    break
                if line:
                    chunk = json.loads(line.decode("utf-8"))
                    token = chunk.get("message", {}).get("content", "")
                    current_chat["messages"][msg_index]["content"] += token
                    response_placeholder.markdown(current_chat["messages"][msg_index]["content"])
                    if chunk.get("done", False):
                        break

    st.session_state.generating = False
    stop_placeholder.empty()
    st.rerun()
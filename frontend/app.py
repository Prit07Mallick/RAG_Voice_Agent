# frontend/app.py
import streamlit as st
import requests
import time
from datetime import datetime

# ========== PAGE CONFIGURATION ==========

st.set_page_config(
    page_title="IT Support Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== CONFIGURATION ==========

API_URL = "http://localhost:8000"

# ========== INITIALIZE SESSION STATE ==========

if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = f"user_{int(time.time())}"

# ========== HELPER FUNCTIONS ==========

def send_message(message: str):
    """Send message to backend API"""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "message": message,
                "session_id": st.session_state.session_id
            },
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            return {
                "response": data.get("response", "No response"),
                "language": data.get("language", "unknown")
            }
        else:
            return {
                "response": f"❌ Error: Server returned status {response.status_code}",
                "language": "english"
            }
            
    except requests.exceptions.Timeout:
        return {
            "response": "⏱️ Request timed out. Please try again.",
            "language": "english"
        }
    except requests.exceptions.ConnectionError:
        return {
            "response": "🔌 Cannot connect to server. Is the backend running?",
            "language": "english"
        }
    except Exception as e:
        return {
            "response": f"❌ Error: {str(e)}",
            "language": "english"
        }

def upload_documents():
    """Upload documents to backend"""
    try:
        response = requests.post(
            f"{API_URL}/upload-documents",
            timeout=120
        )
        return response.json()
    except Exception as e:
        return {
            "status": "error",
            "message": f"Upload failed: {str(e)}"
        }

def check_server_health():
    """Check if backend server is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

# ========== SIDEBAR ==========

with st.sidebar:
    st.title("⚙️ Settings")
    
    # Server status
    server_status = check_server_health()
    if server_status:
        st.success("✅ Backend Connected")
    else:
        st.error("❌ Backend Offline")
        st.info("Start backend: `python api/main.py`")
    
    st.divider()
    
    # Session info
    st.subheader("📊 Session Info")
    st.text_input(
        "Session ID",
        value=st.session_state.session_id,
        disabled=True,
        help="Unique identifier for your conversation"
    )
    
    st.metric("Messages", len(st.session_state.messages))
    
    st.divider()
    
    # Document upload
    st.subheader("📁 Document Management")
    
    st.info("💡 Place your .txt, .pdf, or .docx files in the `./data` folder")
    
    if st.button("📤 Upload Documents", use_container_width=True, disabled=not server_status):
        with st.spinner("Uploading and indexing documents..."):
            result = upload_documents()
            
            if result.get("status") == "success":
                st.success(result.get("message", "Upload successful!"))
                if result.get("documents_count"):
                    st.info(f"Indexed {result['documents_count']} document chunks")
            else:
                st.error(result.get("message", "Upload failed"))
    
    st.divider()
    
    # Clear chat
    st.subheader("🗑️ Actions")
    
    if st.button("Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    # Language info
    st.divider()
    st.subheader("🌍 Supported Languages")
    st.markdown("""
    - 🇬🇧 English
    - 🇮🇳 हिंदी (Hindi)
    - 🇮🇳 বাংলা (Bengali)
    """)

# ========== MAIN CHAT INTERFACE ==========

# Header
st.title("🤖 IT Support Assistant")
st.caption("Ask questions in English, Hindi, or Bengali")

# Connection warning
if not server_status:
    st.warning("⚠️ Backend server is not running. Please start it with `python api/main.py`")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Show language indicator for assistant messages
        if message["role"] == "assistant" and "language" in message:
            language_emoji = {
                "english": "🇬🇧",
                "hindi": "🇮🇳",
                "bengali": "🇮🇳"
            }
            emoji = language_emoji.get(message["language"], "🌍")
            st.caption(f"{emoji} Language: {message['language'].title()}")

# Chat input
if prompt := st.chat_input("Type your question here...", disabled=not server_status):
    
    # Add user message to chat
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get bot response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = send_message(prompt)
            response = result["response"]
            language = result["language"]
            
            st.markdown(response)
            
            # Show language indicator
            language_emoji = {
                "english": "🇬🇧",
                "hindi": "🇮🇳",
                "bengali": "🇮🇳"
            }
            emoji = language_emoji.get(language, "🌍")
            st.caption(f"{emoji} Language: {language.title()}")
    
    # Add assistant response to chat
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "language": language
    })

# ========== FOOTER ==========

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Example Questions:**")
    if st.button("How to reset my password?"):
        st.session_state.messages.append({"role": "user", "content": "How to reset my password?"})
        st.rerun()

with col2:
    if st.button("लैपटॉप खो जाने पर क्या करें?"):
        st.session_state.messages.append({"role": "user", "content": "लैपटॉप खो जाने पर क्या करें?"})
        st.rerun()

with col3:
    if st.button("ওয়াইফাই সংযোগ কীভাবে ঠিক করব?"):
        st.session_state.messages.append({"role": "user", "content": "ওয়াইফাই সংযোগ কীভাবে ঠিক করব?"})
        st.rerun()
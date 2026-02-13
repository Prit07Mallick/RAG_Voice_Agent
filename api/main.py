# api/main.py - FIXED VERSION (Matching n8n)
"""
FastAPI backend with improved language detection and response handling.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn
import traceback
import time

from core.workflow import ImprovedChatbotWorkflow
from core.document_processor import DocumentProcessor
from core.vector_store import VectorStoreManager
from core.prompts.response_formatter import ResponseFormatter
from config.settings import settings


from typing import List, Dict
from core.memory_manager import RedisMemoryManager

# Initialize FastAPI
app = FastAPI(
    title="IT Support Chatbot API",
    version="2.1.0",
    description="Improved RAG chatbot matching n8n accuracy"
)

from api.ws_voice import router as ws_voice_router
app.include_router(ws_voice_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class ChatRequest(BaseModel):
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field("default", description="Session identifier")

class ChatResponse(BaseModel):
    response: str
    session_id: str
    language: str
    processing_time: Optional[float] = None

class UploadResponse(BaseModel):
    status: str
    message: str
    documents_count: Optional[int] = None

# Store chatbot instances per session
_chatbots = {}
_formatter = ResponseFormatter()  # Shared formatter for language detection

def get_chatbot(session_id: str) -> ImprovedChatbotWorkflow:
    """Get or create chatbot instance for session."""
    if session_id not in _chatbots:
        print(f"🤖 Creating new chatbot for session: {session_id}")
        _chatbots[session_id] = ImprovedChatbotWorkflow(session_id)
    return _chatbots[session_id]

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "IT Support Chatbot API v2.1 (N8N-Compatible)",
        "status": "running",
        "endpoints": {
            "chat": "/chat",
            "upload": "/upload-documents",
            "health": "/health"
        }
    }

@app.get("/health")
def health():
    """Health check endpoint"""
    try:
        # Test vector store connection
        vs = VectorStoreManager()
        test_result = vs.search_documents("test", top_k=1)
        
        return {
            "status": "healthy",
            "vector_store": "connected",
            "documents": "available" if test_result else "empty",
            "model": settings.chat_model,
            "temperature": settings.chat_temperature,
            "timestamp": time.time()
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e),
            "timestamp": time.time()
        }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    Processes user query and returns response with detected language.
    """
    start_time = time.time()
    
    try:
        print(f"\n{'='*70}")
        print(f"📞 Chat Request")
        print(f"Session: {request.session_id}")
        print(f"Message: {request.message}")
        print(f"{'='*70}\n")
        
        # Step 1: Detect language (like n8n's Code1 node)
        detected_language = _formatter.detect_language(request.message)
        print(f"🌍 Detected Language: {detected_language}")
        
        # Step 2: Get chatbot for session
        chatbot = get_chatbot(request.session_id)
        
        # Step 3: Process query (like n8n's AI Agent)
        response_text = chatbot.process_query(request.message)
        
        # Step 4: Clean response (like n8n's Code in JavaScript)
        response_text = response_text.strip()
        if response_text.startswith('='):
            response_text = response_text.lstrip('=').strip()
        
        processing_time = time.time() - start_time
        
        print(f"✅ Response generated in {processing_time:.2f}s")
        print(f"📏 Response length: {len(response_text)} chars\n")
        
        return ChatResponse(
            response=response_text,
            session_id=request.session_id,
            language=detected_language,
            processing_time=processing_time
        )
        
    except Exception as e:
        print(f"❌ Chat error: {e}")
        traceback.print_exc()
        
        # Detect language for error message
        error_lang = _formatter.detect_language(request.message)
        
        # Return appropriate error message
        error_messages = {
            "english": (
                "I apologize, but I encountered an error processing your request. "
                "Please try again or contact IT support at +91-6292281738 or it@sampurna.co.in."
            ),
            "hindi": (
                "मुझे खेद है, लेकिन आपके अनुरोध को संसाधित करने में त्रुटि हुई। "
                "कृपया पुनः प्रयास करें या +91-6292281738 या it@sampurna.co.in पर IT सहायता से संपर्क करें।"
            ),
            "bengali": (
                "আমি দুঃখিত, কিন্তু আপনার অনুরোধ প্রক্রিয়া করতে ত্রুটি হয়েছে। "
                "অনুগ্রহ করে আবার চেষ্টা করুন বা +91-6292281738 বা it@sampurna.co.in এ IT সহায়তায় যোগাযোগ করুন।"
            )
        }
        
        return ChatResponse(
            response=error_messages.get(error_lang, error_messages["english"]),
            session_id=request.session_id,
            language=error_lang
        )

@app.post("/upload-documents", response_model=UploadResponse)
async def upload_documents():
    """
    Upload and index documents from ./data directory.
    """
    try:
        print(f"\n{'='*70}")
        print(f"📤 Document Upload Started")
        print(f"{'='*70}\n")
        
        # Process documents
        processor = DocumentProcessor()
        documents = processor.process_directory("./data")
        
        if not documents:
            return UploadResponse(
                status="error",
                message="No documents found in ./data directory"
            )
        
        print(f"📄 Processed {len(documents)} document chunks")
        
        # Upload to vector store
        vector_store = VectorStoreManager()
        result = vector_store.create_index(documents)
        
        # Clear existing chatbot instances (force reload)
        _chatbots.clear()
        print("🔄 Cleared chatbot cache")
        
        print(f"✅ Upload completed successfully\n")
        
        return UploadResponse(
            status="success",
            message=f"Successfully uploaded {len(documents)} document chunks",
            documents_count=len(documents)
        )
        
    except Exception as e:
        print(f"❌ Upload error: {e}")
        traceback.print_exc()
        
        return UploadResponse(
            status="error",
            message=f"Upload failed: {str(e)}"
        )

@app.post("/clear-session")
async def clear_session(session_id: str):
    """Clear a specific session's memory."""
    try:
        if session_id in _chatbots:
            _chatbots[session_id].memory.clear_memory()
            del _chatbots[session_id]
            
        return {
            "status": "success",
            "message": f"Session {session_id} cleared"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@app.get("/sessions")
def list_sessions():
    """List active sessions."""
    return {
        "active_sessions": list(_chatbots.keys()),
        "count": len(_chatbots)
    }

@app.get("/memory/{session_id}")
async def get_memory(session_id: str):
    """
    Get conversation memory for a specific session.
    
    Example: http://localhost:8000/memory/user_123456
    """
    try:
        memory = RedisMemoryManager(session_id)
        history = memory.get_conversation_history()
        
        return {
            "status": "success",
            "session_id": session_id,
            "total_messages": len(history),
            "messages": history
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@app.get("/memory/{session_id}/formatted")
async def get_formatted_memory(session_id: str, n_messages: int = 10):
    """
    Get formatted conversation memory (easier to read).
    
    Example: http://localhost:8000/memory/user_123456/formatted?n_messages=5
    """
    try:
        memory = RedisMemoryManager(session_id)
        history = memory.get_conversation_history()[-n_messages:]
        
        formatted = []
        for i, msg in enumerate(history, 1):
            formatted.append({
                "number": i,
                "role": msg.get("role", "unknown"),
                "content": msg.get("content", ""),
                "timestamp": msg.get("timestamp", "")
            })
        
        return {
            "status": "success",
            "session_id": session_id,
            "showing": len(formatted),
            "total": len(memory.get_conversation_history()),
            "conversation": formatted
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@app.get("/memory/all-sessions")
async def list_all_sessions():
    """
    List all active sessions with message counts.
    
    Example: http://localhost:8000/memory/all-sessions
    """
    try:
        from redis import Redis
        from config.settings import settings
        import json
        
        redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
        
        # Get all chat keys
        keys = redis_client.keys("chat:*:messages")
        
        sessions = []
        for key in keys:
            session_id = key.split(":")[1]
            message_count = redis_client.llen(key)
            
            # Get last message
            last_msg = redis_client.lindex(key, -1)
            last_message = json.loads(last_msg) if last_msg else None
            
            sessions.append({
                "session_id": session_id,
                "message_count": message_count,
                "last_activity": last_message.get("timestamp") if last_message else None
            })
        
        return {
            "status": "success",
            "total_sessions": len(sessions),
            "sessions": sessions
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@app.delete("/memory/{session_id}")
async def delete_memory(session_id: str):
    """
    Delete conversation memory for a specific session.
    
    Example: DELETE http://localhost:8000/memory/user_123456
    """
    try:
        memory = RedisMemoryManager(session_id)
        memory.clear_memory()
        
        # Also clear from active chatbots
        if session_id in _chatbots:
            del _chatbots[session_id]
        
        return {
            "status": "success",
            "message": f"Memory cleared for session: {session_id}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    print("\n" + "="*70)
    print("🚀 Starting IT Support Chatbot API v2.1 (N8N-Compatible)")
    print("="*70)
    print(f"Model: {settings.chat_model}")
    print(f"Temperature: {settings.chat_temperature}")
    print(f"Vector Store: {settings.supabase_table_name}")
    print(f"Memory: Redis ({settings.max_memory_items} exchanges)")
    print(f"Retrieval: {settings.retrieval_top_k} documents")
    print("="*70 + "\n")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    print("\n🛑 Shutting down API...\n")

if __name__ == "__main__":
    print("Starting server...")
    print("Visit: http://localhost:8000")
    print("Docs: http://localhost:8000/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=settings.debug_mode
    )


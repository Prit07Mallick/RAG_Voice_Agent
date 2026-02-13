# 🤖 RAG Chatbot - Complete Code Explanation Guide

**A Beginner-Friendly, Line-by-Line Code Tutorial**

---

## 📚 Table of Contents

1. [What is This Chatbot?](#1-what-is-this-chatbot)
2. [Complete Architecture](#2-complete-architecture)
3. [Folder Structure Explained](#3-folder-structure-explained)
4. [Configuration (settings.py)](#4-configuration-settingspy)
5. [Prompts & Tone (Prompt Files)](#5-prompts--tone-system_promptpy-tone_librarpy)
6. [Language Detection & Formatting](#6-language-detection--formatting-response_formatterpy)
7. [Memory Management (Redis)](#7-memory-management-memory_managerpy)
8. [Document Processing](#8-document-processing-document_processorpy)
9. [Vector Store (Supabase)](#9-vector-store-vector_storepy)
10. [Workflow Orchestration (LangGraph)](#10-workflow-orchestration-workflowpy)
11. [FastAPI Backend](#11-fastapi-backend-apimainpy)
12. [Streamlit Frontend](#12-streamlit-frontend-frontendapppy)
13. [How Everything Works Together](#13-how-everything-works-together)
14. [Example Flow](#14-example-flow-user-query-to-response)
15. [Troubleshooting](#15-troubleshooting)

---

## 1. What is This Chatbot?

### Simple Definition

This is an **AI-powered IT support chatbot** that:
- ✅ Answers IT policy questions accurately
- ✅ Speaks English, Hindi, and Bengali
- ✅ Remembers last 5 conversation exchanges (context)
- ✅ Never makes up information (grounded in documents)
- ✅ Shows the source of information

### Magic Behind It: RAG (Retrieval-Augmented Generation)

```
┌────────────────┐
│  Your Question │
└────────┬───────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 1. Search IT Policy Documents       │
│    (Find relevant information)       │
└─────────────────┬───────────────────┘
                  │
                  ▼
         ┌─────────────────┐
         │ Retrieved Docs  │
         └────────┬────────┘
                  │
                  ▼
┌─────────────────────────────────────┐
│ 2. Ask AI (Gemini) to Answer        │
│    Using documents + your question  │
└─────────────────┬───────────────────┘
                  │
                  ▼
         ┌──────────────────────┐
         │ Accurate Answer      │
         │ With Source Links    │
         └──────────────────────┘
```

**Key Benefit**: AI won't make up false information (no "hallucinations")!

---

## 2. Complete Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      USER                                   │
│                 (Asks Questions)                            │
└────────────────┬────────────────────────────────────────────┘
                 │
                 │ (Chat Interface)
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   STREAMLIT FRONTEND                        │
│              (app.py - User Interface)                      │
│  • Chat window                                             │
│  • Upload documents button                                │
│  • Settings sidebar                                       │
└────────────────┬────────────────────────────────────────────┘
                 │
                 │ (HTTP Requests)
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                  FASTAPI BACKEND                            │
│                   (main.py)                                 │
│  • Receives user message                                   │
│  • Routes to LangGraph workflow                            │
│  • Returns formatted response                              │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│              LANGGRAPH WORKFLOW                             │
│              (workflow.py - Brain)                          │
│  ┌─────────────────────────────────────┐                   │
│  │ 1. Detect Language                  │                   │
│  │    (English/Hindi/Bengali)          │                   │
│  └────────────────┬────────────────────┘                   │
│                   ▼                                          │
│  ┌─────────────────────────────────────┐                   │
│  │ 2. Load Memory from Redis           │                   │
│  │    (Last 5 exchanges)               │                   │
│  └────────────────┬────────────────────┘                   │
│                   ▼                                          │
│  ┌─────────────────────────────────────┐                   │
│  │ 3. Generate Response                │                   │
│  │    • Check if needs doc search      │                   │
│  │    • Query vector database if yes   │                   │
│  │    • Ask Gemini AI to answer        │                   │
│  └────────────────┬────────────────────┘                   │
│                   ▼                                          │
│  ┌─────────────────────────────────────┐                   │
│  │ 4. Save to Memory (Redis)           │                   │
│  │    (Store for context awareness)    │                   │
│  └─────────────────────────────────────┘                   │
└────────────────────────────────────────────────────────────┘
                    ▲
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
   ┌────────┐ ┌──────────┐ ┌────────┐
   │ Gemini │ │ Supabase │ │ Redis  │
   │  LLM   │ │  Vector  │ │ Memory │
   │(Chat)  │ │ Database │ │        │
   └────────┘ └──────────┘ └────────┘
        ▲           ▲
        │ (Ask)     │ (Search)
        └───────────┴───────────┘
```

---

## 3. Folder Structure Explained

```
rag-chatbot/
│
├── 📂 config/
│   └── settings.py
│       └── Loads environment variables (.env file)
│           Contains all API keys and configuration
│
├── 📂 core/
│   ├── 📂 prompts/
│   │   ├── __init__.py
│   │   │   └── Imports all prompts (like packaging)
│   │   │
│   │   ├── system_prompt.py
│   │   │   └── Main instructions for the AI (how to behave)
│   │   │
│   │   ├── vector_db_prompt.py
│   │   │   └── Instructions for document retrieval
│   │   │
│   │   ├── tone_library.py
│   │   │   └── Tone variations for different situations
│   │   │       (urgent, friendly, formal, penalty, etc.)
│   │   │
│   │   └── response_formatter.py
│   │       ├── Language detection (English/Hindi/Bengali)
│   │       └── Response formatting & cleaning
│   │
│   ├── document_processor.py
│   │   └── Loads documents and splits them into chunks
│   │
│   ├── vector_store.py
│   │   └── Connects to Supabase, stores & searches documents
│   │
│   ├── memory_manager.py
│   │   └── Uses Redis to remember conversation history
│   │
│   └── workflow.py
│       └── LangGraph: Orchestrates the entire conversation flow
│
├── 📂 api/
│   └── main.py
│       └── FastAPI backend: Handles HTTP requests from frontend
│
├── 📂 frontend/
│   └── app.py
│       └── Streamlit: Web interface users interact with
│
├── 📂 data/
│   └── (Put your PDF/DOCX/TXT files here)
│       These get processed and stored in vector database
│
├── requirements.txt
│   └── List of all Python packages to install
│
├── .env
│   └── YOUR API KEYS (Google, Supabase, Redis)
│       ⚠️ Keep this secret! Don't share!
│
└── README.md
    └── Setup instructions
```

---

## 4. Configuration (settings.py)

**Location**: `config/settings.py`

This file loads environment variables from `.env` and validates them.

### Line-by-Line Explanation

```python
# ❌ OLD WAY (DON'T DO THIS):
api_key = "sk-12345"  # Hardcoding keys is DANGEROUS!

# ✅ RIGHT WAY (WHAT WE DO):
from pydantic_settings import BaseSettings

# This is like a template for settings
class Settings(BaseSettings):
    # API Keys
    google_api_key: str
    # ↑ Variable name matches your .env: GOOGLE_API_KEY=...
    
    supabase_url: str
    # ↑ Expects SUPABASE_URL in .env file
    
    supabase_service_role_key: str
    # ↑ Super secret key - NEVER share this!
    
    # Model names
    embedding_model: str = "models/text-embedding-004"
    # ↑ Default value (if not in .env, use this)
    
    chat_model: str = "gemini-2.5-pro"
    # ↑ Which Gemini model to use
    
    # Temperature controls randomness of AI responses
    chat_temperature: float = 0.0
    # ↑ 0.0 = Always same answer (consistent)
    #   1.0 = Random answers (creative but unreliable)
    
    # Database settings
    supabase_table_name: str = "it_documents"
    # ↑ Name of table where documents are stored
    
    # Memory settings
    max_memory_items: int = 5
    # ↑ Remember last 5 conversation exchanges
    
    # Retrieval settings
    retrieval_top_k: int = 15
    # ↑ When searching documents, get top 15 most relevant
    
    # Document chunking
    chunk_size: int = 1000
    # ↑ Split documents into pieces of 1000 characters
    
    chunk_overlap: int = 200
    # ↑ Each chunk overlaps by 200 chars with previous
    #   This prevents cutting sentences in half
    
    class Config:
        env_file = ".env"
        # ↑ Load from .env file
        
        env_file_encoding = "utf-8"
        # ↑ File encoding (handles special characters)
        
        extra = "ignore"
        # ↑ Ignore unknown variables in .env


# Create a global instance
settings = Settings()
# ↑ NOW you can do: settings.google_api_key (anywhere in code)

# Validation function
def validate_settings():
    errors = []
    
    if not settings.google_api_key:
        errors.append("Missing GOOGLE_API_KEY in .env")
        # ↑ Check if key is empty
    
    if errors:
        raise ValueError(f"Configuration errors: {errors}")
        # ↑ If any errors, crash immediately with helpful message
```

### .env File Example

```env
# .env - Store this safely, NEVER commit to Git!

GOOGLE_API_KEY=AIzaSy...your-long-key-here...
SUPABASE_URL=https://xyz.supabase.co
SUPABASE_KEY=eyJhbGc...your-key...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGc...SUPER-SECRET...
REDIS_URL=redis://default:password@host:port

CHAT_MODEL=gemini-2.5-pro
CHAT_TEMPERATURE=0.0
RETRIEVAL_TOP_K=15
```

---

## 5. Prompts & Tone (system_prompt.py, tone_library.py)

### What Are Prompts?

A **prompt** is an instruction you give to the AI that says: "Act like this" or "Follow these rules".

```python
# Example:
prompt = "You are a helpful IT support assistant. Never make up information."

# Without this, AI might:
# ❌ Talk like a pirate
# ❌ Make up false facts
# ❌ Ignore document context

# With good prompts:
# ✅ Always helpful
# ✅ Only uses document facts
# ✅ Appropriate tone
```

### system_prompt.py - The Brain's Instructions

```python
SYSTEM_PROMPT = """
Your primary goal is to answer IT questions accurately using only 
the provided IT policy documents.

### Core Rules:

1. **Never Make Up Information**
   ❌ DON'T: "The penalty is $1000" (if not in documents)
   ✅ DO: "The document doesn't mention this amount"

2. **Detect User Language**
   • User types in English? → Respond in English
   • User types in Hindi? → Respond in Hindi
   • User types in Bengali? → Respond in Bengali

3. **Always Show Source**
   Add at the end:
   📚 Source: [Link to document]

4. **Handle Typos & Variations**
   ✅ "laptop kho gaya" → Understand as "laptop lost"
   ✅ "WiFi na jane" → Understand as "WiFi issue"
"""
```

### tone_library.py - Different "Voices"

Think of tone as "personality". The AI should respond differently based on the situation:

```python
TONE_LIBRARY = {
    "urgent_problem": {
        "english": "Sorry to hear that — let's sort this out right away.",
        "hindi": "मुझे खेद है — हम इसे तुरंत सुलझाएंगे।",
        "bengali": "দুঃখিত শুনে — আমরা এখনই সমাধান করব।"
    },
    # ↑ When user says: "My laptop is broken!"
    #   AI starts with empathy
    
    "casual_help": {
        "english": "Happy to help — here's what you need.",
        "hindi": "मदद करके खुशी हुई — ये रहा जवाब।",
        "bengali": "সহায়তা করতে পেরে খুশি — এখানে উত্তরটি।"
    },
    # ↑ When user casually asks: "What's the WiFi password?"
    #   AI is friendly and casual
    
    "formal_policy": {
        "english": "As per policy, here are the steps.",
        "hindi": "नीति के अनुसार, ये कदम हैं।",
        "bengali": "নীতিমালা অনুযায়ী, এই ধাপগুলি রয়েছে।"
    },
    # ↑ When discussing official procedures
    #   AI is formal and authoritative
}

# Function to detect tone
def detect_tone_from_query(query: str) -> str:
    if "broken" in query.lower():
        return "urgent_problem"
        # ↑ Key words detected → Choose urgent tone
    
    elif "penalty" in query.lower():
        return "pricing_penalty"
        # ↑ About money → Professional tone
    
    else:
        return "casual_help"
        # ↑ Default → Friendly tone
```

**Why Different Tones?**
- ✅ More human-like conversations
- ✅ Users feel heard and understood
- ✅ Appropriate response level for situation

---

## 6. Language Detection & Formatting (response_formatter.py)

### The Problem

User can type in 3 languages:
- English: "How to reset password?"
- Hindi: "पासवर्ड कैसे रीसेट करें?"
- Bengali: "পাসওয়ার্ড কীভাবে রিসেট করব?"

**AI must detect which language and respond in same language.**

### The Solution: Language Detection

```python
class ResponseFormatter:
    def detect_language(self, text: str) -> str:
        """
        Detects language with 3 levels of certainty
        """
        
        # Level 1: Check for native script (most reliable)
        # Hindi characters: ऀ-ॿ (Unicode range)
        hindi_chars = re.compile(r'[\u0900-\u097F]')
        hindi_count = len(hindi_chars.findall(text))
        
        if hindi_count >= 3:
            return "hindi"
        # ↑ If 3+ Hindi characters found → Definitely Hindi
        
        # Bengali characters: ঀ-৿ (Unicode range)
        bengali_chars = re.compile(r'[\u0980-\u09FF]')
        bengali_count = len(bengali_chars.findall(text))
        
        if bengali_count >= 3:
            return "bengali"
        # ↑ If 3+ Bengali characters found → Definitely Bengali
        
        
        # Level 2: Check for romanized keywords
        # Romanized = typing in native language using Latin letters
        # Example: "laptop kho gaya" = "laptop lost" in romanized Bengali
        
        text_lower = text.lower()
        
        hindi_patterns = [
            'kaise', 'kya', 'kyu',      # How, What, Why in Hindi
            'hai', 'hain', 'nahi',      # Is, Are, Not
            'laptop', 'kho'             # Lost laptop
        ]
        
        hindi_score = sum(
            1 for pattern in hindi_patterns 
            if pattern in text_lower
        )
        # ↑ Count how many Hindi keywords found
        
        bengali_patterns = [
            'kivabe', 'keno', 'kaj',    # How, Why, Work in Bengali
            'karchena', 'hoche', 'hobe' # Doesn't work, Is happening, Will happen
        ]
        
        bengali_score = sum(
            1 for pattern in bengali_patterns 
            if pattern in text_lower
        )
        # ↑ Count how many Bengali keywords found
        
        if bengali_score >= 2:
            return "bengali"
        elif hindi_score >= 2:
            return "hindi"
        
        
        # Level 3: Default to English
        return "english"
        # ↑ If no patterns match, assume English
```

### Example Usage

```python
formatter = ResponseFormatter()

# Test 1: Native script
result = formatter.detect_language("पासवर्ड कैसे रीसेट करें?")
# ↑ Output: "hindi" (detected from देवनागरी script)

# Test 2: Romanized Hindi
result = formatter.detect_language("laptop kho gaya")
# ↑ Output: "hindi" (detected from "kho" + "gaya")

# Test 3: English
result = formatter.detect_language("How to reset password?")
# ↑ Output: "english" (no Hindi/Bengali patterns)
```

---

## 7. Memory Management (memory_manager.py)

### Why Do We Need Memory?

Without memory:
```
User: "I lost my laptop"
Bot: "Have you reported it to IT?"

User: "How much penalty will I pay?"
Bot: "For what? I don't remember..."  ❌ Bad!
```

With memory (our code):
```
User: "I lost my laptop"
Bot: "Have you reported it?"

User: "How much penalty?"
Bot: "For the lost laptop, the penalty is $500."  ✅ Good!
```

### How It Works: Redis

```python
class RedisMemoryManager:
    def __init__(self, session_id: str = "default"):
        self.session_id = session_id
        self.key = f"chat:{session_id}:messages"
        # ↑ Create unique key like: "chat:user_12345:messages"
        
        try:
            self.redis_client = redis.Redis.from_url(
                settings.redis_url,
                decode_responses=True
            )
            # ↑ Connect to Redis server
            
            self.redis_client.ping()
            # ↑ Test connection by sending "ping"
            print("✅ Redis connected")
            
        except:
            print("❌ Redis not available")
            self.redis_client = None
            self.memory_storage = []
            # ↑ Fall back to in-memory storage if Redis fails
    
    
    def add_message(self, role: str, content: str):
        """
        Save message to memory
        
        role = "user" or "assistant"
        content = the actual message text
        """
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        # ↑ Create message object with metadata
        
        if self.redis_client:
            # Save to Redis
            self.redis_client.rpush(
                self.key,
                json.dumps(message)
            )
            # ↑ rpush = "right push" (append to list)
            
            # Keep only last N messages (don't store forever)
            count = self.redis_client.llen(self.key)
            if count > settings.max_memory_items * 2:  # 10 messages max
                self.redis_client.ltrim(
                    self.key,
                    -settings.max_memory_items * 2,
                    -1
                )
                # ↑ Delete old messages, keep only last 10
        else:
            # Fall back to in-memory list
            self.memory_storage.append(message)
            if len(self.memory_storage) > settings.max_memory_items * 2:
                self.memory_storage = self.memory_storage[-10:]
    
    
    def get_conversation_history(self) -> List[Dict]:
        """
        Retrieve all messages from this session
        """
        
        if self.redis_client:
            messages_json = self.redis_client.lrange(self.key, 0, -1)
            # ↑ lrange = "list range"
            #   0, -1 = from first to last (all messages)
            
            return [json.loads(msg) for msg in messages_json]
            # ↑ Convert JSON strings back to Python dictionaries
        else:
            return self.memory_storage
```

### Visual Memory Storage

```
Redis (Key: "chat:user_123:messages")
┌─────────────────────────────────┐
│ [0] {role: "user", content: "Hi"}           │ Oldest
│ [1] {role: "assistant", content: "Hello"}   │
│ [2] {role: "user", content: "..."}          │
│ [3] {role: "assistant", content: "..."}     │
│ [4] {role: "user", content: "?"}            │ Newest
└─────────────────────────────────┘

When get_conversation_history() called:
↓
Returns all 5 messages as Python dicts
↓
LangGraph uses this for context awareness
```

---

## 8. Document Processing (document_processor.py)

### The Problem

You have PDF, DOCX, TXT files with IT policy. But:
- ❌ Too long for AI to read in one go
- ❌ Need to break into searchable pieces
- ❌ Need to turn into embeddings (numbers)

### The Solution: Chunking

```python
from llama_index.core import SimpleDirectoryReader

class DocumentProcessor:
    def __init__(self):
        self.text_splitter = SentenceSplitter(
            chunk_size=1000,      # Each chunk = ~1000 characters
            chunk_overlap=200     # Next chunk starts 200 chars before previous ends
        )
        # ↑ This prevents cutting sentences in half
        
        # Example:
        # ────────────────────────────────────────────────
        # Original: "...The policy states that... employees..."
        # ────────────────────────────────────────────────
        #
        # Chunk 1: "...The policy states that employees must..."
        #          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ (1000 chars)
        #
        # Chunk 2: "...that employees must follow... guidelines..."
        #          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ (overlaps by 200)
    
    def load_documents(self, data_dir: str = "./data") -> List[Document]:
        """
        Load all documents from folder
        """
        
        reader = SimpleDirectoryReader(data_dir, recursive=True)
        # ↑ Create reader for directory
        #    recursive=True means read subfolders too
        
        documents = reader.load_data()
        # ↑ Load all PDF, DOCX, TXT files
        
        print(f"📄 Loaded {len(documents)} documents")
        # ↑ Print how many files found
        
        return documents
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split each document into chunks
        """
        
        chunks = self.text_splitter.get_nodes_from_documents(documents)
        # ↑ Split using sentence splitter
        #    Tries not to cut in middle of sentence
        
        print(f"✂️ Split into {len(chunks)} chunks")
        return chunks
    
    def process_directory(self, data_dir: str = "./data") -> List[Document]:
        """
        Complete pipeline: Load → Split → Return
        """
        
        documents = self.load_documents(data_dir)
        # ↑ Step 1: Load all files
        
        chunks = self.chunk_documents(documents)
        # ↑ Step 2: Split into chunks
        
        return chunks
        # ↑ Step 3: Return ready-to-embed chunks


# Usage example:
processor = DocumentProcessor()
chunks = processor.process_directory("./data")

# Output:
# 📄 Loaded 3 documents
# ✂️ Split into 487 chunks
# Now ready to store in vector database!
```

### Visual Chunking Example

```
Original IT Policy (8000 characters total)
┌─────────────────────────────────────────────┐
│                                             │
│  LAPTOP POLICY                              │
│                                             │
│  1. All laptops are company property...    │ 1200 chars
│                                             │
│  2. Lost devices must be reported...       │ 1500 chars
│                                             │
│  3. Penalties are as follows:              │ 900 chars
│     ...                                    │
└─────────────────────────────────────────────┘

After chunking with chunk_size=1000, overlap=200:

Chunk 1 (1000 chars):         Chunk 2 (1000 chars):
┌──────────────────┐         ┌──────────────────┐
│ LAPTOP POLICY    │         │ ...property...   │
│ 1. All laptops   │────┬────│ 2. Lost devices  │
│ are company...   │    └────│ must be...       │
│ 2. Lost devices  │         │ 3. Penalties...  │
│ must be...       │         │ (overlap area)   │
└──────────────────┘         └──────────────────┘
        ↓                            ↓
    Store in                    Store in
   Supabase                    Supabase

Now searchable! Each chunk has an embedding (vector representation)
```

---

## 9. Vector Store (vector_store.py)

### What is a Vector Store?

```
Regular Database:
┌─────────────────────┐
│ Document Content    │
│ "Laptop policy..." │
└─────────────────────┘

Vector Database:
┌─────────────────────────────────────┐
│ Document Content:                   │
│ "Laptop policy..."                  │
│                                     │
│ Vector (Numbers):                   │
│ [0.34, -0.12, 0.89, 0.21, ...]    │ (768 numbers)
│                                     │
│ Metadata:                           │
│ {source: "policy.pdf", page: 1}    │
└─────────────────────────────────────┘

When user asks: "Laptop policy?"
↓
Convert question to vector: [0.35, -0.13, 0.88, 0.22, ...]
↓
Compare vectors: "Laptop policy" vector is similar to stored vector!
↓
Return: "Laptop policy document"
```

### Code Explanation

```python
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from supabase import create_client

class VectorStoreManager:
    def __init__(self):
        # Step 1: Create embeddings model
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=settings.google_api_key
        )
        # ↑ Google's Gemini Embedding model
        #   Converts text → 768-dimensional vector
        
        # Step 2: Connect to Supabase
        self.supabase = create_client(
            settings.supabase_url,
            settings.supabase_service_role_key
        )
        # ↑ Initialize Supabase client
        #    Uses service role key (full permissions)
        
        # Step 3: Verify connection
        result = self.supabase.table("it_documents")\
            .select("*", count="exact")\
            .limit(1)\
            .execute()
        print(f"✅ Connected with {result.count} documents")
    
    
    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar documents using embeddings
        """
        
        # Step 1: Convert user's query to embedding
        query_embedding = self.embeddings.embed_query(query)
        # ↑ "How to reset laptop password?" 
        #    becomes [0.12, -0.45, 0.78, ...]
        
        # Step 2: Call Supabase function
        response = self.supabase.rpc(
            "match_it_documents",
            {
                'query_embedding': query_embedding,
                'match_count': top_k * 2
            }
        ).execute()
        # ↑ rpc = "remote procedure call"
        #    Calls PostgreSQL function that does:
        #    "Find documents most similar to this vector"
        
        # Step 3: Process results
        results = response.data or []
        
        if results:
            print(f"📊 Found {len(results)} documents")
            for i, doc in enumerate(results[:3]):
                similarity = doc.get('similarity', 0)
                content = doc.get('content', '')[:100]
                print(f" [{i+1}] Similarity: {similarity:.3f}")
        
        # Step 4: Return top K results
        return results[:top_k]
    
    
    def create_index(self, documents: List) -> str:
        """
        Store documents in Supabase with embeddings
        """
        
        success_count = 0
        
        for i, doc in enumerate(documents):
            try:
                # Extract text from document
                if hasattr(doc, 'text'):
                    text = doc.text
                elif hasattr(doc, 'page_content'):
                    text = doc.page_content
                else:
                    text = str(doc)
                
                # Limit length (avoid embedding errors)
                text = text[:8000]
                # ↑ Gemini embedding has limits
                
                # Skip empty documents
                if not text.strip():
                    continue
                
                # Generate embedding
                embedding = self.embeddings.embed_query(text)
                # ↑ Convert to vector
                
                # Extract metadata
                metadata = doc.metadata if hasattr(doc, 'metadata') else {}
                
                # Store in Supabase
                self.supabase.table("it_documents").insert({
                    "content": text,
                    "metadata": metadata,
                    "embedding": embedding  # The 768-number vector
                }).execute()
                
                success_count += 1
                
                # Progress update every 5 documents
                if (i + 1) % 5 == 0:
                    print(f" Progress: {i+1}/{len(documents)}")
            
            except Exception as e:
                print(f" ⚠️ Failed document {i+1}: {e}")
        
        return f"✅ Uploaded {success_count} documents"
```

---

## 10. Workflow Orchestration (workflow.py)

### What is LangGraph?

LangGraph is like a flowchart for conversations. It defines:
- **Nodes**: Steps to execute
- **Edges**: Flow between steps
- **State**: Data passed between steps

### Complete Workflow

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict

# Step 1: Define the State (data container)
class ChatState(TypedDict):
    """What data flows through the workflow"""
    user_input: str              # User's message
    language: str               # Detected language
    conversation_history: List[Dict]  # Previous messages
    retrieved_context: str      # Documents from vector DB
    response: str               # AI's response
    is_troubleshooting: bool    # Type of query


# Step 2: Create the Workflow
class ImprovedChatbotWorkflow:
    def __init__(self, session_id: str = "default"):
        # Initialize components
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-pro",
            temperature=0.0,  # Consistent responses
            max_output_tokens=2048
        )
        # ↑ AI model that generates responses
        
        self.vector_store = VectorStoreManager()
        # ↑ For searching documents
        
        self.memory = RedisMemoryManager(session_id)
        # ↑ For remembering conversation history
        
        self.formatter = ResponseFormatter()
        # ↑ For language detection & formatting
        
        # Build the workflow
        self.workflow = self._build_workflow()
    
    
    def _build_workflow(self) -> StateGraph:
        """
        Define the conversation flow
        """
        
        workflow = StateGraph(ChatState)
        # ↑ Create workflow with ChatState as data container
        
        # Add 4 nodes (steps)
        workflow.add_node("detect_language", self.detect_language)
        workflow.add_node("load_memory", self.load_memory)
        workflow.add_node("generate_response", self.generate_response)
        workflow.add_node("save_memory", self.save_memory)
        
        # Define flow (edges)
        workflow.set_entry_point("detect_language")
        # ↑ Start here
        
        workflow.add_edge("detect_language", "load_memory")
        # ↑ After language detection, load memory
        
        workflow.add_edge("load_memory", "generate_response")
        # ↑ After memory loaded, generate response
        
        workflow.add_edge("generate_response", "save_memory")
        # ↑ After generation, save to memory
        
        workflow.add_edge("save_memory", END)
        # ↑ Then finish
        
        return workflow.compile()
        # ↑ Compile into executable graph


    # Node 1: Detect Language
    def detect_language(self, state: ChatState) -> Dict:
        """
        Detect which language user typed in
        """
        
        language = self.formatter.detect_language(state["user_input"])
        print(f"🌍 Detected language: {language}")
        
        return {
            "language": language,
            "is_troubleshooting": self._is_troubleshooting_query(
                state["user_input"]
            ),
            "current_step": 0
        }
        # ↑ Update state with detected language


    # Node 2: Load Memory
    def load_memory(self, state: ChatState) -> Dict:
        """
        Load conversation history from Redis
        """
        
        history = self.memory.get_conversation_history()
        print(f"💾 Loaded {len(history)} previous messages")
        
        return {
            "conversation_history": history
        }
        # ↑ Update state with memory


    # Node 3: Generate Response (THE CORE)
    def generate_response(self, state: ChatState) -> Dict:
        """
        This is where the magic happens!
        """
        
        # Build message list for LLM
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            # ↑ Tell AI how to behave
        ]
        
        # Add previous messages as context
        for msg in state["conversation_history"]:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
        
        # Add current user message
        messages.append(HumanMessage(content=state["user_input"]))
        
        # Bind tools (vector search) to LLM
        llm_with_tools = self.llm.bind_tools([self.vector_tool])
        
        # First call: Let AI decide if it needs document search
        print("📤 Sending to LLM...")
        response = llm_with_tools.invoke(messages)
        
        # Check if LLM wants to use the vector search tool
        if hasattr(response, 'tool_calls') and response.tool_calls:
            print("🔧 LLM requested document search")
            
            tool_call = response.tool_calls[0]
            query = tool_call['args']['query']  # Extract search query
            
            # Execute the tool (search documents)
            tool_result = self.vector_tool.func(query)
            
            # Add results to messages
            messages.append(response)
            messages.append(ToolMessage(
                content=f"Retrieved documents:\n{tool_result}",
                tool_call_id=tool_call.get('id')
            ))
            
            # Second call: Ask LLM to answer using retrieved documents
            print("📤 Sending retrieved docs to LLM...")
            final_response = self.llm.invoke(messages)
            response_text = final_response.content
        else:
            # No tool call needed, use LLM response directly
            response_text = response.content
        
        print(f"✅ Generated {len(response_text)} character response")
        
        return {
            "response": response_text,
            "retrieved_context": tool_result if tool_calls else ""
        }


    # Node 4: Save Memory
    def save_memory(self, state: ChatState) -> Dict:
        """
        Save this exchange to Redis for future context
        """
        
        self.memory.add_message("user", state["user_input"])
        self.memory.add_message("assistant", state["response"])
        print("💾 Saved to memory")
        
        return {}


    # Main execution
    def process_query(self, user_input: str) -> str:
        """
        Run the entire workflow
        """
        
        # Create initial state
        initial_state = ChatState(
            user_input=user_input,
            language="english",
            conversation_history=[],
            retrieved_context="",
            response="",
            is_troubleshooting=False,
            current_step=0
        )
        
        # Execute workflow
        final_state = self.workflow.invoke(initial_state)
        
        return final_state["response"]
```

### Visual Workflow Execution

```
User: "Laptop kho gaya" (Lost my laptop in Bengali)
│
▼
┌──────────────────────────────────┐
│ Node 1: detect_language          │
│ Input: "Laptop kho gaya"         │
│ Output: language="bengali"       │
└──────────────────┬───────────────┘
                   │
                   ▼
┌──────────────────────────────────┐
│ Node 2: load_memory              │
│ Query Redis for session history  │
│ Output: [previous messages]      │
└──────────────────┬───────────────┘
                   │
                   ▼
┌──────────────────────────────────┐
│ Node 3: generate_response        │
│                                  │
│ 1. Build message list:           │
│    - System prompt               │
│    - Previous messages           │
│    - Current message             │
│                                  │
│ 2. Call LLM with tools:          │
│    LLM says: "Need to search"    │
│                                  │
│ 3. Execute tool:                 │
│    Search: "Lost laptop"         │
│    Result: "Report to IT..."     │
│                                  │
│ 4. Call LLM again with results:  │
│    Response: "আপনার ল্যাপটপ..." │
│                                  │
│ Output: response="..."           │
└──────────────────┬───────────────┘
                   │
                   ▼
┌──────────────────────────────────┐
│ Node 4: save_memory              │
│ Save to Redis:                   │
│ - User: "Laptop kho gaya"        │
│ - Assistant: "আপনার ল্যাপটপ..."  │
└──────────────────┬───────────────┘
                   │
                   ▼
            Response sent!
```

---

## 11. FastAPI Backend (api/main.py)

### What is FastAPI?

FastAPI is a web framework that:
- Creates HTTP endpoints (routes)
- Accepts requests from frontend
- Processes them using your chatbot
- Returns responses

### Code Explanation

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Create FastAPI app
app = FastAPI(
    title="IT Support Chatbot API",
    version="2.1.0"
)

# Allow requests from any origin (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow Streamlit frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ↑ Without this, Streamlit can't talk to FastAPI!


# Define request/response models
class ChatRequest(BaseModel):
    """What frontend sends to backend"""
    message: str
    session_id: str = "default"

class ChatResponse(BaseModel):
    """What backend sends to frontend"""
    response: str
    session_id: str
    language: str
    processing_time: float = None


# Store chatbot instances
_chatbots = {}

def get_chatbot(session_id: str) -> ImprovedChatbotWorkflow:
    """
    Get existing chatbot or create new one for session
    
    Why? So each user has their own conversation memory!
    """
    if session_id not in _chatbots:
        print(f"Creating chatbot for session: {session_id}")
        _chatbots[session_id] = ImprovedChatbotWorkflow(session_id)
    return _chatbots[session_id]


# Endpoint 1: Root
@app.get("/")
def root():
    """
    http://localhost:8000/
    Returns API info
    """
    return {
        "message": "IT Support Chatbot API v2.1",
        "endpoints": {
            "chat": "/chat",
            "upload": "/upload-documents",
            "health": "/health"
        }
    }


# Endpoint 2: Health Check
@app.get("/health")
def health():
    """
    http://localhost:8000/health
    Check if system is working
    """
    try:
        # Test vector store
        vs = VectorStoreManager()
        test = vs.search_documents("test", top_k=1)
        
        return {
            "status": "healthy",
            "vector_store": "connected",
            "documents": "available" if test else "empty"
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e)
        }


# Endpoint 3: Main Chat Endpoint
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    http://localhost:8000/chat
    POST body: {"message": "How to reset password?", "session_id": "user_123"}
    
    Response: {"response": "...", "language": "english", ...}
    """
    
    start_time = time.time()
    
    try:
        print(f"\n{'='*70}")
        print(f"Chat Request: {request.message}")
        print(f"Session: {request.session_id}")
        print(f"{'='*70}\n")
        
        # Step 1: Detect language
        detected_language = _formatter.detect_language(request.message)
        
        # Step 2: Get chatbot for this session
        chatbot = get_chatbot(request.session_id)
        
        # Step 3: Process query (calls entire workflow)
        response_text = chatbot.process_query(request.message)
        
        # Step 4: Clean response
        response_text = response_text.strip()
        
        processing_time = time.time() - start_time
        
        return ChatResponse(
            response=response_text,
            session_id=request.session_id,
            language=detected_language,
            processing_time=processing_time
        )
    
    except Exception as e:
        print(f"❌ Error: {e}")
        error_message = "I encountered an error. Please try again."
        return ChatResponse(
            response=error_message,
            session_id=request.session_id,
            language="english"
        )


# Endpoint 4: Upload Documents
@app.post("/upload-documents")
async def upload_documents():
    """
    http://localhost:8000/upload-documents
    POST (no body needed)
    
    Loads documents from ./data folder and stores in Supabase
    """
    
    try:
        print(f"{'='*70}")
        print(f"Document Upload Started")
        print(f"{'='*70}\n")
        
        # Load and process documents
        processor = DocumentProcessor()
        documents = processor.process_directory("./data")
        
        if not documents:
            return {
                "status": "error",
                "message": "No documents found in ./data"
            }
        
        # Upload to vector store
        vector_store = VectorStoreManager()
        result = vector_store.create_index(documents)
        
        # Clear chatbot cache (force reload)
        _chatbots.clear()
        
        return {
            "status": "success",
            "message": f"Uploaded {len(documents)} document chunks",
            "documents_count": len(documents)
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": f"Upload failed: {str(e)}"
        }


# Endpoint 5: Clear Session Memory
@app.post("/clear-session")
async def clear_session(session_id: str):
    """
    http://localhost:8000/clear-session?session_id=user_123
    POST (no body)
    
    Delete memory for specific session
    """
    if session_id in _chatbots:
        _chatbots[session_id].memory.clear_memory()
        del _chatbots[session_id]
        return {"status": "success", "message": "Session cleared"}
    else:
        return {"status": "error", "message": "Session not found"}


# Endpoint 6: List Active Sessions
@app.get("/sessions")
def list_sessions():
    """
    http://localhost:8000/sessions
    GET (no body)
    
    Show all active conversation sessions
    """
    return {
        "active_sessions": list(_chatbots.keys()),
        "count": len(_chatbots)
    }


# Run the server
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",  # Listen on all interfaces
        port=8000,       # Port number
        reload=False     # Don't auto-reload
    )
    
    # Run with: python api/main.py
    # Server starts at: http://localhost:8000
```

---

## 12. Streamlit Frontend (frontend/app.py)

### What is Streamlit?

Streamlit is a Python library that creates web interfaces without HTML/CSS/JavaScript knowledge.

```python
import streamlit as st
import requests

# ========== PAGE CONFIGURATION ==========
st.set_page_config(
    page_title="IT Support Chatbot",  # Browser tab title
    page_icon="🤖",                   # Browser tab emoji
    layout="wide",                    # Wide layout (use full width)
    initial_sidebar_state="expanded"  # Show sidebar by default
)

# ========== INITIALIZE SESSION STATE ==========
# Streamlit re-runs entire script on every interaction
# Session state persists values across reruns

if "messages" not in st.session_state:
    st.session_state.messages = []
    # ↑ Initialize empty message list

if "session_id" not in st.session_state:
    st.session_state.session_id = f"user_{int(time.time())}"
    # ↑ Create unique ID for this user's session


# ========== HELPER FUNCTIONS ==========

def send_message(message: str) -> Dict:
    """
    Send message to FastAPI backend and get response
    """
    try:
        response = requests.post(
            "http://localhost:8000/chat",
            json={
                "message": message,
                "session_id": st.session_state.session_id
            },
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            return {
                "response": data.get("response"),
                "language": data.get("language")
            }
        else:
            return {
                "response": f"Error: {response.status_code}",
                "language": "english"
            }
    
    except requests.exceptions.Timeout:
        return {
            "response": "⏱️ Request timed out",
            "language": "english"
        }
    
    except Exception as e:
        return {
            "response": f"❌ Error: {str(e)}",
            "language": "english"
        }


def upload_documents():
    """Send request to upload documents"""
    response = requests.post(
        "http://localhost:8000/upload-documents",
        timeout=120
    )
    return response.json()


def check_server_health() -> bool:
    """Check if backend is running"""
    try:
        response = requests.get(
            "http://localhost:8000/health",
            timeout=5
        )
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
        disabled=True
    )
    st.metric("Messages", len(st.session_state.messages))
    
    st.divider()
    
    # Document upload
    st.subheader("📁 Document Management")
    st.info("💡 Place files in ./data folder")
    
    if st.button("📤 Upload Documents", disabled=not server_status):
        with st.spinner("Uploading..."):
            result = upload_documents()
            if result.get("status") == "success":
                st.success(result.get("message"))
            else:
                st.error(result.get("message"))
    
    st.divider()
    
    # Clear chat
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()


# ========== MAIN CHAT INTERFACE ==========

st.title("🤖 IT Support Assistant")
st.caption("Ask in English, Hindi, or Bengali")

# Connection warning
if not server_status:
    st.warning("⚠️ Backend not running")

# Display message history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Show language for assistant messages
        if message["role"] == "assistant" and "language" in message:
            language_emoji = {
                "english": "🇬🇧",
                "hindi": "🇮🇳",
                "bengali": "🇮🇳"
            }
            emoji = language_emoji.get(message["language"], "🌍")
            st.caption(f"{emoji} {message['language'].title()}")


# Chat input
if prompt := st.chat_input("Type your question...", disabled=not server_status):
    # Add user message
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
            st.caption(f"{emoji} {language.title()}")
        
        # Save to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "language": language
        })


# ========== FOOTER ==========

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("How to reset my password?"):
        st.session_state.messages.append({
            "role": "user",
            "content": "How to reset my password?"
        })
        st.rerun()

with col2:
    if st.button("लैपटॉप खो जाने पर क्या करें?"):
        st.session_state.messages.append({
            "role": "user",
            "content": "लैपटॉप खो जाने पर क्या करें?"
        })
        st.rerun()

with col3:
    if st.button("ওয়াইফাই সংযোগ কীভাবে ঠিক করব?"):
        st.session_state.messages.append({
            "role": "user",
            "content": "ওয়াইফাই সংযোগ কীভাবে ঠিক করব?"
        })
        st.rerun()
```

---

## 13. How Everything Works Together

### Complete Data Flow

```
1. USER TYPES QUESTION IN STREAMLIT
   "Laptop kho gaya" (Bengali)
                    ↓
2. STREAMLIT SENDS HTTP REQUEST TO FASTAPI
   POST /chat with: {message: "Laptop kho gaya", session_id: "user_123"}
                    ↓
3. FASTAPI RECEIVES AND CREATES CHATBOT INSTANCE
   get_chatbot("user_123") → Creates ImprovedChatbotWorkflow
                    ↓
4. WORKFLOW EXECUTES (LangGraph)
   
   Node 1: Detect Language
   └─ Detects: "bengali"
   
   Node 2: Load Memory
   └─ Retrieves from Redis: [
       {role: "user", content: "Previous question"},
       {role: "assistant", content: "Previous answer"}
     ]
   
   Node 3: Generate Response
   ├─ Builds messages for LLM:
   │  - System prompt (how to behave)
   │  - Previous messages (context)
   │  - Current message
   │
   ├─ Sends to Gemini with tools:
   │  - LLM decides: "Need to search documents"
   │
   ├─ Calls Vector Tool:
   │  ├─ Query: "Lost laptop"
   │  ├─ Converts to embedding: [0.12, -0.34, ...]
   │  └─ Searches Supabase table
   │     └─ Finds similar documents
   │        └─ Returns: "Report lost devices to IT..."
   │
   ├─ Sends search results back to LLM:
   │  └─ LLM generates final response in Bengali:
   │     "আপনার ল্যাপটপ হারিয়ে গেলে তাৎক্ষণিকভাবে..."
   
   Node 4: Save Memory
   └─ Saves to Redis:
      {role: "user", content: "Laptop kho gaya"}
      {role: "assistant", content: "আপনার ল্যাপটপ..."}
                    ↓
5. FASTAPI RETURNS RESPONSE
   {
     response: "আপনার ল্যাপটপ...",
     language: "bengali",
     session_id: "user_123"
   }
                    ↓
6. STREAMLIT DISPLAYS RESPONSE
   Shows message with 🇮🇳 bengali indicator
   Saves to chat history
   User sees formatted, contextual answer!
```

---

## 14. Example Flow: User Query to Response

### Real Example: User Asks in Hindi

**Input**: "Laptop kho gaya toh kyaa karna chahiye?" (What should I do if I lose my laptop?)

**Step-by-Step Processing**:

```
1. LANGUAGE DETECTION
   Input: "Laptop kho gaya toh kyaa karna chahiye?"
   Search for keywords: "kho gaya" (lost), "kyaa" (what), "karna" (do)
   Result: Matched 3 Hindi patterns
   Output: language = "hindi" ✅

2. MEMORY LOADING
   Check Redis: "chat:user_12345:messages"
   Find previous messages from this session
   Output: history = [previous 5 exchanges] or [] (if new session)

3. MESSAGE BUILDING
   messages = [
     SystemMessage: "You are ITHelpBot...",
     # (Optional) HumanMessage: "Previous question",
     # (Optional) AIMessage: "Previous answer",
     HumanMessage: "Laptop kho gaya toh kyaa karna chahiye?"
   ]

4. LLM DECIDES IF TOOL NEEDED
   Gemini analyzes: "User asks about lost laptop"
   Decision: "YES, need to search documents"
   Tool to call: "IT_Vector_Agent"
   Query: "Lost laptop reporting procedure"

5. VECTOR SEARCH
   Query text: "Lost laptop reporting procedure"
   Convert to embedding: [0.45, -0.12, 0.89, ...] (768 numbers)
   Search Supabase:
   ├─ Compare with all stored documents
   ├─ Find most similar (highest cosine similarity)
   └─ Return top 15:
      ✓ "Devices lost must be reported within 24 hours"
      ✓ "Contact IT helpdesk immediately"
      ✓ "Penalty for lost device is ₹5000"

6. SECOND LLM CALL
   Send retrieved documents + original question to LLM:
   "Based on these documents, answer in HINDI:
    Lost laptop reporting process"
   
   LLM generates:
   "आपका लैपटॉप खो गया है, तो तुरंत निम्नलिखित कदम उठाएं:
    1. 24 घंटे के भीतर IT हेल्पडेस्क को रिपोर्ट करें
    2. +91-6292281738 पर कॉल करें
    3. ...
    नीति के अनुसार, खोए हुए डिवाइस के लिए दंड ₹5000 है।"

7. SAVE TO MEMORY
   Add to Redis:
   - role: "user"
     content: "Laptop kho gaya toh kyaa karna chahiye?"
   - role: "assistant"
     content: "आपका लैपटॉप खो गया है..."

8. RETURN TO FRONTEND
   {
     response: "आपका लैपटॉप खो गया है...",
     language: "hindi",
     session_id: "user_12345"
   }

9. DISPLAY TO USER
   ✅ Message displayed in chat
   ✅ 🇮🇳 hindi indicator shown
   ✅ User can ask follow-up question
```

---

## 15. Troubleshooting

### Common Issues & Solutions

#### Issue 1: "Backend not connecting"

```
Error: "❌ Backend Offline" in Streamlit

Solution:
1. Check if backend is running:
   $ python api/main.py
   
   You should see:
   INFO: Uvicorn running on http://0.0.0.0:8000

2. If not running, make sure:
   - Virtual environment activated: (venv)
   - All dependencies installed: pip install -r requirements.txt
   - .env file exists with API keys
   - GOOGLE_API_KEY is set

3. Check logs for errors:
   Look at terminal output for specific error messages
```

#### Issue 2: "No documents found"

```
Error: When uploading, says "No documents found"

Solution:
1. Create data folder:
   $ mkdir data

2. Add documents to data folder:
   $ cp your-policy.pdf data/
   $ cp your-guide.docx data/
   
3. Supported formats: .pdf, .docx, .txt

4. Click "Upload Documents" button

5. Check terminal for progress:
   📄 Loaded 3 documents
   ✂️ Split into 487 chunks
```

#### Issue 3: "Redis connection failed"

```
Error: "❌ Redis not available"

Solution:
1. Check if Redis is running:
   Test: python -c "import redis; r = redis.Redis.from_url('redis://...'); r.ping()"

2. If using Redis Cloud:
   - Check REDIS_URL in .env
   - Make sure URL format is correct:
     redis://default:PASSWORD@HOST:PORT

3. If using local Redis:
   - Install Redis: https://redis.io/install
   - Start Redis: redis-server
   - Update .env: REDIS_URL=redis://localhost:6379

4. Without Redis, chatbot still works but:
   - Won't remember conversation history
   - Uses in-memory fallback storage
```

#### Issue 4: "API Key errors"

```
Error: "Missing GOOGLE_API_KEY" or "Supabase connection failed"

Solution:
1. Check .env file exists:
   $ ls -la .env

2. Verify all required keys:
   - GOOGLE_API_KEY
   - SUPABASE_URL
   - SUPABASE_SERVICE_ROLE_KEY
   - REDIS_URL

3. Keys should NOT be quoted in .env:
   ✅ GOOGLE_API_KEY=AIzaSy...
   ❌ GOOGLE_API_KEY="AIzaSy..."

4. Generate new keys if expired:
   - Google API: https://aistudio.google.com/app/apikey
   - Supabase: Project Settings → API Keys
   - Redis Cloud: Account → Create new database
```

#### Issue 5: "Response is generic/wrong"

```
Error: Bot gives same response to different questions

Solution:
1. Check temperature setting:
   - Should be 0.0 for consistency
   - Check settings.py: chat_temperature = 0.0

2. Upload documents:
   - Ensure documents are in /data folder
   - Click "Upload Documents"
   - Check terminal shows documents loaded

3. Check vector search is working:
   - Backend health: http://localhost:8000/health
   - Should show: "documents": "available"

4. If still wrong, check:
   - Document content is relevant
   - Documents are readable (not images)
   - Supabase table has embeddings
```

---

## Summary Table

| Component | Purpose | Language | Key Technology |
|-----------|---------|----------|-----------------|
| **settings.py** | Configuration & validation | Python | Pydantic |
| **system_prompt.py** | AI behavior instructions | Text | Prompt Engineering |
| **tone_library.py** | Different response styles | Python | Pattern Matching |
| **response_formatter.py** | Language detection | Python | Regex |
| **document_processor.py** | Load & chunk documents | Python | LlamaIndex |
| **vector_store.py** | Search documents | Python | Supabase + Embeddings |
| **memory_manager.py** | Remember conversations | Python | Redis |
| **workflow.py** | Orchestrate flow | Python | LangGraph |
| **main.py** | Backend API | Python | FastAPI |
| **app.py** | Frontend UI | Python | Streamlit |

---

## Quick Start Checklist

- [ ] Clone repository
- [ ] Create virtual environment: `python -m venv venv`
- [ ] Activate: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
- [ ] Install: `pip install -r requirements.txt`
- [ ] Create `.env` file with API keys
- [ ] Create `data/` folder and add IT policy documents
- [ ] Start backend: `python api/main.py`
- [ ] Start frontend: `streamlit run frontend/app.py`
- [ ] Upload documents via sidebar button
- [ ] Ask your first question!

---

**Congratulations! You now understand the complete RAG Chatbot architecture!** 🎉

For deeper understanding, study these files in order:
1. `config/settings.py` - Foundation
2. `core/prompts/*` - AI Instructions
3. `core/memory_manager.py` - Context Awareness
4. `core/vector_store.py` - Knowledge Retrieval
5. `core/workflow.py` - Orchestration Logic
6. `api/main.py` - API Endpoints
7. `frontend/app.py` - User Interface
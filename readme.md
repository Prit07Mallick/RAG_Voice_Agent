# 🤖 RAG-Powered IT Support Chatbot

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.124+-green.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0+-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> A production-ready Retrieval-Augmented Generation (RAG) chatbot built with LangGraph, LlamaIndex, and LangChain. Supports multilingual conversations (English, Hindi, Bengali) and provides accurate, policy-based responses with source attribution.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [How It Works](#-how-it-works)
- [Troubleshooting](#-troubleshooting)
- [Best Practices](#-best-practices)
- [FAQ](#-faq)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 Overview

This chatbot is designed for IT support teams to provide instant, accurate answers to common IT questions. It uses **Retrieval-Augmented Generation (RAG)** to combine the power of Large Language Models (LLMs) with your organization's specific IT documentation.

### What is RAG?

RAG (Retrieval-Augmented Generation) is an AI technique that:
1. **Retrieves** relevant information from your documents
2. **Augments** the user's question with this context
3. **Generates** accurate responses based on both

This ensures the chatbot:
- ✅ Never makes up information (reduces hallucinations)
- ✅ Always provides source-backed answers
- ✅ Stays up-to-date without retraining the model

---

## ✨ Key Features

### 🌍 **Multilingual Support**
- Detects and responds in **English**, **Hindi (हिंदी)**, and **Bengali (বাংলা)**
- Handles romanized text (e.g., "laptop kho gaya")
- Seamless language switching mid-conversation

### 🔍 **Intelligent Document Search**
- Vector-based semantic search using **Gemini embeddings**
- Retrieves top 15 most relevant document chunks
- Handles typos and variations in queries

### 🧠 **Stateful Conversations**
- Powered by **LangGraph** for complex workflow orchestration
- Remembers last 5 conversation exchanges via **Redis**
- Understands context from previous messages

### 🛠️ **Troubleshooting Assistant**
- Step-by-step guided troubleshooting
- Tracks progress through checklist items
- Adapts based on user responses

### 📚 **Source Attribution**
- Cites specific policy documents and annexures
- Provides clickable links to original sources
- Transparent about information origin

### 🔄 **Real-time Updates**
- No model retraining needed for new policies
- Simply update documents in the `/data` folder
- Instant knowledge base refresh

---

## 🏗️ Architecture

```
┌─────────────┐
│   User      │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────┐
│         Streamlit Frontend                  │
│  (User Interface + Chat Display)            │
└──────────────────┬──────────────────────────┘
                   │ HTTP Request
                   ▼
┌─────────────────────────────────────────────┐
│         FastAPI Backend                     │
│  • REST API endpoints                       │
│  • Session management                       │
│  • Request validation                       │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│         LangGraph Workflow                  │
│  ┌────────────────────────────────────┐    │
│  │ 1. Detect Language                 │    │
│  │    ↓                               │    │
│  │ 2. Load Memory (Redis)             │    │
│  │    ↓                               │    │
│  │ 3. Generate Response               │    │
│  │    • Check if continuation         │    │
│  │    • Use vector tool if needed     │    │
│  │    • Format response               │    │
│  │    ↓                               │    │
│  │ 4. Save to Memory                  │    │
│  └────────────────────────────────────┘    │
└──────────────────┬──────────────────────────┘
                   │
      ┌────────────┼────────────┐
      │            │            │
      ▼            ▼            ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ Gemini   │ │ Supabase │ │  Redis   │
│   LLM    │ │  Vector  │ │ Memory   │
│          │ │   Store  │ │  Store   │
└──────────┘ └──────────┘ └──────────┘
```

### Workflow Explanation

1. **User Input**: User types a question in Streamlit
2. **API Call**: Frontend sends HTTP POST to FastAPI backend
3. **Language Detection**: System detects query language (English/Hindi/Bengali)
4. **Memory Load**: Retrieves last 5 conversation exchanges from Redis
5. **LLM Processing**: 
   - LangGraph orchestrates the workflow
   - LLM decides if it needs to search documents
   - If needed, vector tool searches Supabase
   - LLM generates response using retrieved context
6. **Response**: Answer sent back to user in their language
7. **Memory Save**: Conversation saved to Redis for continuity

---

## 🛠️ Technology Stack

### Core Framework
- **LangGraph**: Stateful orchestration and workflow management
- **LangChain**: LLM integration and prompt engineering
- **LlamaIndex**: Document processing and chunking

### AI & Embeddings
- **Google Gemini 2.5 Pro**: Chat model for generation
- **Text-Embedding-004**: Semantic embeddings

### Storage
- **Supabase + pgvector**: Vector database for document storage
- **Redis**: Conversation memory management

### Backend
- **FastAPI**: REST API framework
- **Pydantic**: Data validation

### Frontend
- **Streamlit**: Interactive web interface

### Additional Libraries
- **pypdf**: PDF document processing
- **python-docx**: Word document support
- **sentence-transformers**: Embedding utilities

---

## 📁 Project Structure

```
rag-chatbot/
│
├── 📂 config/                      # Configuration files
│   └── settings.py                 # Environment variables & settings
│
├── 📂 core/                        # Core application logic
│   ├── 📂 prompts/                 # Prompt templates & libraries
│   │   ├── __init__.py
│   │   ├── system_prompt.py        # Main chatbot instructions
│   │   ├── vector_db_prompt.py     # Retrieval instructions
│   │   ├── tone_library.py         # Multilingual tone templates
│   │   └── response_formatter.py   # Language detection & formatting
│   │
│   ├── document_processor.py       # Document loading & chunking
│   ├── vector_store.py             # Supabase vector operations
│   ├── memory_manager.py           # Redis conversation memory
│   └── workflow.py                 # LangGraph workflow definition
│
├── 📂 api/                         # Backend API
│   └── main.py                     # FastAPI application
│
├── 📂 frontend/                    # User interface
│   └── app.py                      # Streamlit chat interface
│
├── 📂 data/                        # Document storage
│   └── (Place your .txt, .pdf, .docx files here)
│
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (create this)
└── README.md                       # This file
```

### Key Components Explained

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Workflow** | Orchestrates conversation flow | `core/workflow.py` |
| **Vector Store** | Searches documents | `core/vector_store.py` |
| **Memory** | Tracks conversation history | `core/memory_manager.py` |
| **Prompts** | Guides LLM behavior | `core/prompts/system_prompt.py` |
| **API** | Handles requests | `api/main.py` |
| **Frontend** | User interface | `frontend/app.py` |

---

## 📋 Prerequisites

Before installing, ensure you have:

### Required Accounts & API Keys

1. **Google AI API Key** (for Gemini)
   - Visit: https://aistudio.google.com/app/apikey
   - Click "Get API Key"
   - Free tier available

2. **Supabase Account** (for Vector Database)
   - Sign up: https://supabase.com
   - Create a new project
   - Enable pgvector extension
   - Note your project URL and keys

3. **Redis Instance** (for Memory)
   - Option 1: Redis Cloud (free tier)
     - Sign up: https://redis.com/try-free/
   - Option 2: Local Redis
     - Install: https://redis.io/docs/install/

### System Requirements

- **Python**: 3.9 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 500MB for dependencies
- **Internet**: Required for API calls

### Check Your Python Version

```bash
python --version
# Should show Python 3.9.x or higher
```

---

## 🚀 Installation

Follow these steps carefully. Each step is explained in detail.

### Step 1: Clone the Repository

```bash
# Create a project folder
mkdir my-rag-chatbot
cd my-rag-chatbot

# If using Git (recommended)
git clone <your-repo-url> .

# Or manually download and extract the project files
```

### Step 2: Create Virtual Environment

A virtual environment keeps your project dependencies isolated.

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

### Step 3: Install Dependencies

```bash
# Upgrade pip first
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt

# This will take 5-10 minutes depending on your internet speed
```

**What gets installed?**
- FastAPI, Streamlit (web frameworks)
- LangChain, LangGraph, LlamaIndex (AI frameworks)
- Supabase, Redis clients (database connectors)
- PDF/DOCX processors
- And more! (See requirements.txt for full list)

### Step 4: Set Up Supabase Vector Database

#### 4.1 Create Table and Function

Login to your Supabase project → SQL Editor → Run this SQL:

```sql
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create documents table
CREATE TABLE it_documents (
    id BIGSERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    metadata JSONB,
    embedding VECTOR(768)  -- Adjust dimension if using different embedding model
);

-- Create index for faster similarity search
CREATE INDEX ON it_documents USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Create match function for similarity search
CREATE OR REPLACE FUNCTION match_it_documents(
    query_embedding VECTOR(768),
    match_count INT DEFAULT 5,
    filter JSONB DEFAULT '{}'
)
RETURNS TABLE(
    id BIGINT,
    content TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        it_documents.id,
        it_documents.content,
        it_documents.metadata,
        1 - (it_documents.embedding <=> query_embedding) AS similarity
    FROM it_documents
    WHERE metadata @> filter
    ORDER BY it_documents.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;
```

#### 4.2 Get Your Credentials

In Supabase Dashboard:
- **Project URL**: Settings → API → Project URL
- **Anon Key**: Settings → API → Project API keys → anon/public
- **Service Role Key**: Settings → API → Project API keys → service_role

⚠️ **Important**: Keep service_role key secret! Never commit it to Git.

---

## ⚙️ Configuration

### Step 1: Create .env File

Create a file named `.env` in your project root:

```bash
# On Windows
type nul > .env

# On macOS/Linux
touch .env
```

### Step 2: Add Your Configuration

Open `.env` in a text editor and add:

```env
# ========== GOOGLE GEMINI API ==========
GOOGLE_API_KEY=your_google_api_key_here

# ========== SUPABASE CONFIGURATION ==========
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here

# Vector database settings
SUPABASE_TABLE_NAME=it_documents
SUPABASE_MATCH_FUNCTION=match_it_documents

# ========== REDIS CONFIGURATION ==========
# Option 1: Redis Cloud
REDIS_URL=redis://default:password@host:port

# Option 2: Local Redis
# REDIS_URL=redis://localhost:6379

# ========== MODEL CONFIGURATION ==========
EMBEDDING_MODEL=models/text-embedding-004
CHAT_MODEL=gemini-2.5-pro
CHAT_TEMPERATURE=0.0

# ========== RETRIEVAL SETTINGS ==========
RETRIEVAL_TOP_K=15
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_MEMORY_ITEMS=5

# ========== OPTIONAL SETTINGS ==========
LOG_LEVEL=INFO
DEBUG_MODE=true
```

### Configuration Explained

| Setting | Description | Example |
|---------|-------------|---------|
| `GOOGLE_API_KEY` | Your Gemini API key | `AIzaSy...` |
| `SUPABASE_URL` | Your Supabase project URL | `https://xyz.supabase.co` |
| `SUPABASE_SERVICE_ROLE_KEY` | Service role key (keep secret!) | `eyJhbG...` |
| `REDIS_URL` | Redis connection string | `redis://...` |
| `CHAT_MODEL` | Which Gemini model to use | `gemini-2.5-pro` |
| `CHAT_TEMPERATURE` | Response randomness (0=deterministic) | `0.0` |
| `RETRIEVAL_TOP_K` | How many documents to retrieve | `15` |
| `CHUNK_SIZE` | Size of document chunks | `1000` |
| `MAX_MEMORY_ITEMS` | Conversation exchanges to remember | `5` |

### Step 3: Verify Configuration

```bash
# Test if environment variables load correctly
python -c "from config.settings import settings; print('✅ Config loaded successfully')"
```

---

## 📚 Usage

### 1. Prepare Your Documents

Place your IT policy documents in the `data/` folder:

```bash
rag-chatbot/
├── data/
│   ├── it_policy.pdf
│   ├── laptop_usage_guidelines.docx
│   ├── troubleshooting_guide.txt
│   └── faq.pdf
```

**Supported formats**: PDF, DOCX, TXT

### 2. Upload Documents to Vector Database

```bash
# Start the backend API
python api/main.py
```

Then, either:
- **Option A**: Use Streamlit UI (Step 3 below) → Sidebar → "Upload Documents" button
- **Option B**: Use API directly:

```bash
curl -X POST http://localhost:8000/upload-documents
```

This will:
- Load all documents from `data/` folder
- Split them into chunks (1000 tokens each)
- Generate embeddings using Gemini
- Store in Supabase vector database

**Expected output**: "Successfully uploaded X document chunks"

### 3. Start the Chatbot

#### Terminal 1: Start Backend

```bash
# Make sure virtual environment is activated
python api/main.py

# You should see:
# INFO: Uvicorn running on http://0.0.0.0:8000
# ✅ Backend connected
```

#### Terminal 2: Start Frontend

```bash
# In a new terminal, activate venv again
streamlit run frontend/app.py

# Browser will open automatically at http://localhost:8501
```

### 4. Chat with Your Bot

In the Streamlit interface:

1. **Check Server Status**: Sidebar should show "✅ Backend Connected"
2. **Type your question**: e.g., "What is the laptop policy?"
3. **Get instant response**: With source citations
4. **Continue conversation**: Bot remembers context

**Example Queries**:
- "How do I reset my password?"
- "Laptop kho jane par kya karna chahiye?" (Hindi)
- "WiFi connection kivabe thik korbo?" (Bengali)

---

## 🔍 How It Works

### The Complete RAG Pipeline

#### Phase 1: Document Indexing (One-time Setup)

```
📄 IT Policy PDF
    ↓
[Load Document]
    ↓
[Split into Chunks]
├─ Chunk 1: "Laptops are company property..."
├─ Chunk 2: "Password must be 12+ characters..."
└─ Chunk 3: "Lost devices must be reported..."
    ↓
[Generate Embeddings]
├─ Vector 1: [0.23, 0.45, -0.12, ...]
├─ Vector 2: [0.67, -0.34, 0.89, ...]
└─ Vector 3: [-0.45, 0.78, 0.23, ...]
    ↓
[Store in Supabase]
💾 Vector Database Ready!
```

#### Phase 2: Query Processing (Every User Question)

```
User Query: "What is the password policy?"
    ↓
[1. Detect Language] → English
    ↓
[2. Load Memory] → Last 5 exchanges
    ↓
[3. Embed Query] → [0.56, -0.23, 0.78, ...]
    ↓
[4. Vector Search] 
    Search Supabase for similar embeddings
    ↓
[5. Retrieve Context]
├─ "Password must be 12+ characters..."
├─ "Include special symbols..."
└─ "Change every 90 days..."
    ↓
[6. Augment Prompt]
    "Based on this policy: [context]
     Answer: What is the password policy?"
    ↓
[7. LLM Generation]
    Gemini processes augmented prompt
    ↓
[8. Format Response]
    "According to company policy, passwords must:
     • Be 12+ characters long
     • Include special symbols
     • Be changed every 90 days
     
     Source: IT Security Policy"
    ↓
[9. Save to Memory] → Redis
    ↓
✓ Response sent to user
```

### Key Technologies in Action

#### LangGraph Workflow

```python
# Simplified workflow structure
workflow = StateGraph(ChatState)

# Add processing nodes
workflow.add_node("detect_language", detect_language_func)
workflow.add_node("load_memory", load_memory_func)
workflow.add_node("generate_response", generate_response_func)
workflow.add_node("save_memory", save_memory_func)

# Define execution order
workflow.set_entry_point("detect_language")
workflow.add_edge("detect_language", "load_memory")
workflow.add_edge("load_memory", "generate_response")
workflow.add_edge("generate_response", "save_memory")
workflow.add_edge("save_memory", END)
```

#### Vector Tool (RAG Magic)

```python
# This tool is called by the LLM when it needs information
def search_it_documents(query: str) -> str:
    # 1. Generate embedding for query
    query_vector = embeddings.embed_query(query)
    
    # 2. Search Supabase for similar vectors
    results = supabase.rpc(
        'match_it_documents',
        {
            'query_embedding': query_vector,
            'match_count': 15
        }
    ).execute()
    
    # 3. Return text from top matches
    return format_retrieved_documents(results)
```

---

## 🐛 Troubleshooting

### Common Issues and Solutions

#### Issue: "Backend Offline" in Streamlit

**Symptoms**: Red error message in sidebar

**Solutions**:
1. Check if backend is running:
   ```bash
   # Should show Uvicorn output
   python api/main.py
   ```
2. Verify port 8000 is not in use:
   ```bash
   # On Windows
   netstat -ano | findstr :8000
   
   # On macOS/Linux
   lsof -i :8000
   ```
3. Check firewall settings

#### Issue: "No documents found" error

**Solutions**:
1. Verify documents are in `data/` folder
2. Check supported formats (PDF, DOCX, TXT)
3. Ensure documents are not empty or corrupted
4. Try uploading again via API:
   ```bash
   curl -X POST http://localhost:8000/upload-documents
   ```

#### Issue: "Invalid API key" error

**Solutions**:
1. Check `.env` file exists in project root
2. Verify `GOOGLE_API_KEY` is set correctly
3. Ensure no extra spaces in the key
4. Try regenerating key at https://aistudio.google.com

#### Issue: Vector search returns no results

**Solutions**:
1. Verify Supabase table has data:
   ```sql
   SELECT COUNT(*) FROM it_documents;
   ```
2. Check embedding dimensions match (768 for text-embedding-004)
3. Rebuild vector index:
   ```sql
   DROP INDEX IF EXISTS it_documents_embedding_idx;
   CREATE INDEX ON it_documents USING ivfflat (embedding vector_cosine_ops);
   ```

#### Issue: Redis connection failed

**Solutions**:
1. Verify `REDIS_URL` in `.env` is correct
2. Test connection:
   ```bash
   redis-cli -u redis://your-connection-string ping
   # Should return: PONG
   ```
3. Check Redis instance is running:
   ```bash
   # Local Redis
   redis-cli ping
   ```
4. Temporary workaround: System falls back to in-memory storage automatically

#### Issue: Language detection not working

**Symptoms**: Responds in wrong language

**Solutions**:
1. Use clearer language indicators:
   - Instead of: "kya policy hai"
   - Try: "laptop policy kya hai" or "laptop ke liye kya policy hai"
2. Check `response_formatter.py` for language patterns
3. Report persistent issues with specific examples

#### Issue: Slow responses (>10 seconds)

**Solutions**:
1. Reduce `RETRIEVAL_TOP_K` in `.env`:
   ```env
   RETRIEVAL_TOP_K=5  # Instead of 15
   ```
2. Check Supabase response time in logs
3. Optimize vector index:
   ```sql
   CREATE INDEX ON it_documents USING ivfflat (embedding vector_cosine_ops)
   WITH (lists = 200);  -- Increase lists
   ```
4. Consider using faster embedding model

#### Issue: Out of memory errors

**Solutions**:
1. Reduce chunk size:
   ```env
   CHUNK_SIZE=500  # Instead of 1000
   ```
2. Process documents in batches
3. Increase system RAM or use cloud deployment

---

## 💡 Best Practices

### Document Management

#### ✅ DO

- **Use clear, structured documents**: Well-formatted PDFs/DOCX work best
- **Include metadata**: Add document titles, sections, dates
- **Update regularly**: Re-upload when policies change
- **Organize by topic**: Group related documents
- **Test queries**: Verify important questions return correct answers

#### ❌ DON'T

- Don't upload scanned PDFs without OCR
- Don't use very short documents (<200 words)
- Don't mix unrelated topics in one file
- Don't forget to re-upload after edits
- Don't upload sensitive data without encryption

### Query Optimization

**For Better Results**:
- Be specific: "laptop password policy" vs "password"
- Use full questions: "How do I reset password?" vs "reset"
- Include context: "Lost laptop penalty amount" vs "penalty"

**Supported Query Types**:
- ✅ Policy questions: "What is the vacation policy?"
- ✅ How-to questions: "How do I file a ticket?"
- ✅ Troubleshooting: "Internet not working"
- ✅ Multi-step processes: "Onboarding procedure"

### Performance Tuning

**For Faster Responses**:
```env
# Reduce retrieval count
RETRIEVAL_TOP_K=5

# Use faster model (less accurate)
CHAT_MODEL=gemini-2.0-flash-exp

# Increase temperature for creativity
CHAT_TEMPERATURE=0.3
```

**For Better Accuracy**:
```env
# Increase retrieval count
RETRIEVAL_TOP_K=20

# Use best model
CHAT_MODEL=gemini-2.5-pro

# Deterministic responses
CHAT_TEMPERATURE=0.0
```

### Security Best Practices

1. **Never commit `.env` to Git**:
   ```bash
   # Add to .gitignore
   echo ".env" >> .gitignore
   ```

2. **Rotate API keys regularly**: Every 90 days

3. **Use environment-specific configs**:
   - `.env.development`
   - `.env.production`

4. **Limit CORS origins** in production:
   ```python
   # api/main.py
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://yourdomain.com"]  # Not "*"
   )
   ```

5. **Enable rate limiting**: Prevent abuse

---

## ❓ FAQ

### General Questions

**Q: Do I need coding experience to use this?**  
A: Basic Python knowledge helps, but this README is written for beginners. Follow the steps carefully and you'll succeed!

**Q: How much does it cost to run?**  
A: Using free tiers:
- Google Gemini: Free tier (60 requests/min)
- Supabase: Free tier (500MB database, 2GB bandwidth)
- Redis Cloud: Free tier (30MB)
- Total: $0/month for light usage

**Q: Can I use this for my company?**  
A: Yes! Just replace the IT documents with your company policies. Review privacy requirements first.

**Q: Does it work offline?**  
A: No, it requires internet for:
- API calls to Gemini
- Supabase queries
- Redis connection

**Q: How accurate are the responses?**  
A: Very accurate when documents are well-written. The system never invents information—it only uses what's in your documents.

### Technical Questions

**Q: Why LangGraph instead of just LangChain?**  
A: LangGraph provides:
- Stateful orchestration (tracks conversation state)
- Better control over complex workflows
- Easier debugging and monitoring
- Support for cyclic flows

**Q: Can I use a different LLM?**  
A: Yes! Replace in `core/workflow.py`:
```python
from langchain_openai import ChatOpenAI
self.llm = ChatOpenAI(model="gpt-4")
```

**Q: Can I use a different vector database?**  
A: Yes! Options:
- **ChromaDB**: Simpler, local-first
- **Pinecone**: Managed cloud service
- **Weaviate**: Advanced features
- **FAISS**: Fastest for millions of vectors

Update `core/vector_store.py` accordingly.

**Q: How do I add more languages?**  
A: Add patterns to `core/prompts/response_formatter.py`:
```python
# Add language detection patterns
french_patterns = ['bonjour', 'merci', 'comment', ...]
```

**Q: Can I use this for voice conversations?**  
A: Not directly, but you can integrate:
- Speech-to-text: Google Speech API, Whisper
- Text-to-speech: Google TTS, ElevenLabs

**Q: How do I deploy to production?**  
A: Options:
1. **Cloud platforms**: AWS, GCP, Azure
2. **Container**: Use Docker (create Dockerfile)
3. **Serverless**: FastAPI on Vercel/Render
4. **Streamlit Cloud**: Deploy frontend directly

### Troubleshooting Questions

**Q: Why are responses slow?**  
A: Common causes:
- Too many retrieved documents (reduce `RETRIEVAL_TOP_K`)
- Slow vector database (optimize indexes)
- Large conversation history (reduce `MAX_MEMORY_ITEMS`)
- Network latency (check API response times)

**Q: How do I reset everything?**  
A:
```bash
# Clear Redis memory
redis-cli FLUSHALL

# Clear Supabase table
# In Supabase SQL Editor:
TRUNCATE it_documents;

# Re-upload documents
curl -X POST http://localhost:8000/upload-documents
```

---

## 🤝 Contributing

We welcome contributions! Here's how:

### Reporting Bugs

1. Check existing issues first
2. Create detailed bug report with:
   - Steps to reproduce
   - Expected vs actual behavior
   - Error messages/screenshots
   - Environment details (OS, Python version)

### Suggesting Features

1. Open an issue with tag `enhancement`
2. Describe the feature and use case
3. Provide examples if possible

### Code Contributions

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Make changes with clear comments
4. Test thoroughly
5. Submit pull request with description

### Code Style

- Follow PEP 8 for Python
- Add docstrings to functions
- Keep functions small (<50 lines)
- Use type hints where possible

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain**: For the amazing LLM framework
- **LangGraph**: For stateful workflow orchestration
- **LlamaIndex**: For document processing utilities
- **Supabase**: For vector database infrastructure
- **Google**: For Gemini API access
- **Streamlit**: For rapid UI development

---

## 📞 Support

- **Documentation**: This README
- **Code Explanation**: See `CODE_EXPLANATION.md`
- **Issues**: Open a GitHub issue
- **Email**: your-email@example.com

---

## 🚀 What's Next?

### Planned Features

- [ ] Multi-modal support (images, audio)

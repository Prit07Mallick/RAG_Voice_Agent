# core/workflow.py - FIXED VERSION (Matching n8n)
"""
LangGraph workflow matching n8n's successful pattern.
Key fixes: 
1. Better continuation handling
2. Proper tool argument extraction
3. Enhanced context awareness
4. Language detection integration
"""

from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_core.tools import Tool

from core.vector_store import VectorStoreManager
from core.memory_manager import RedisMemoryManager
from core.prompts import SYSTEM_PROMPT
from core.prompts.response_formatter import ResponseFormatter
from config.settings import settings
import re


class ChatState(TypedDict):
    """State for the chatbot workflow"""
    user_input: str
    language: str
    conversation_history: List[Dict]
    retrieved_context: str
    response: str
    is_troubleshooting: bool
    current_step: int


class ImprovedChatbotWorkflow:
    """
    Improved workflow matching n8n's successful pattern.
    Uses vector store as a TOOL with proper argument handling.
    """
    
    def __init__(self, session_id: str = "default"):
        print(f"\n{'='*70}")
        print(f"🤖 INITIALIZING CHATBOT (N8N-STYLE)")
        print(f"Session: {session_id}")
        print(f"{'='*70}\n")
        
        self.session_id = session_id
        
        # Use temperature 0 for consistency (matching n8n)
        # CRITICAL: Temperature must be 0 for deterministic responses
        self.llm = ChatGoogleGenerativeAI(
            model=settings.chat_model,
            temperature=0.0,
            google_api_key=settings.google_api_key,
            max_output_tokens=2048  # Ensure complete responses
        )
        
        self.vector_store = VectorStoreManager()
        self.memory = RedisMemoryManager(session_id)
        self.formatter = ResponseFormatter(llm=self.llm)
        
        # Create vector search tool (like n8n)
        self.vector_tool = self._create_vector_tool()
        
        self.workflow = self._build_workflow()
    
    def _create_vector_tool(self) -> Tool:
        """
        Create a vector search tool similar to n8n's "retrieve-as-tool" mode.
        """
        def search_it_documents(query: str) -> str:
            """
            Search IT policy documents for relevant information.
            
            Args:
                query: The search query (should be in English for best results)
            
            Returns:
                Relevant document excerpts
            """
            print(f"🔍 Tool called with query: {query}")
            
            # Get more documents for better context (matching n8n)
            docs = self.vector_store.search_documents(query, top_k=15)
            
            if not docs:
                return "No relevant information found in IT policy documents."
            
            # Format documents with clear separation
            context_parts = []
            for i, doc in enumerate(docs, 1):
                content = doc.get('content', '').strip()
                if content:
                    context_parts.append(f"\n--- Document {i} ---\n{content}\n")
            
            result = "\n".join(context_parts)
            print(f"📄 Retrieved {len(docs)} documents, {len(result)} chars")
            return result
        
        return Tool(
            name="IT_Vector_Agent",
            description=(
                "### IT Document Retrieval Tool\n\n"
                "**Role:** Highly efficient information retrieval system for `it_documents`.\n\n"
                "**Objective:** Provide the most relevant and accurate document snippets from the "
                "`it_documents` knowledge base based on the user's query.\n\n"
                "**Core Rules:**\n"
                "- Strict Grounding: Only return information explicitly present in `it_documents`\n"
                "- No Interpretation: Do not interpret, summarize, or generate conversational text\n"
                "- No Fabrication: Never fabricate details (values, dates, names, policies, penalties)\n"
                "- Language Agnostic: Process queries regardless of input language\n\n"
                "Use this tool for ANY question about IT policies, procedures, troubleshooting, or penalties."
            ),
            func=search_it_documents
        )
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow"""
        
        workflow = StateGraph(ChatState)
        
        # Add nodes
        workflow.add_node("detect_language", self.detect_language)
        workflow.add_node("load_memory", self.load_memory)
        workflow.add_node("generate_response", self.generate_response)
        workflow.add_node("save_memory", self.save_memory)
        
        # Define edges
        workflow.set_entry_point("detect_language")
        workflow.add_edge("detect_language", "load_memory")
        workflow.add_edge("load_memory", "generate_response")
        workflow.add_edge("generate_response", "save_memory")
        workflow.add_edge("save_memory", END)
        
        return workflow.compile()
    
    def detect_language(self, state: ChatState) -> Dict[str, Any]:
        """Detect language using improved detection"""
        language = self.formatter.detect_language(state["user_input"])
        print(f"🌍 Detected language: {language.upper()}")
        
        return {
            "language": language,
            "is_troubleshooting": self._is_troubleshooting_query(state["user_input"]),
            "current_step": 0
        }
    
    def _is_troubleshooting_query(self, text: str) -> bool:
        """Detect if query is about troubleshooting"""
        patterns = [
            r'\b(not working|broken|error|issue|problem|fix|repair|troubleshoot)\b',
            r'\b(kaj karchena|hariye|bhul|samadhan)\b',  # Bengali
            r'\b(kaam nahi kar|kharab|galat|theek)\b',   # Hindi
        ]
        return any(re.search(pat, text.lower()) for pat in patterns)
    
    def load_memory(self, state: ChatState) -> Dict[str, Any]:
        """Load conversation history"""
        history = self.memory.get_conversation_history()
        
        # Format last 10 messages (5 exchanges) for context
        formatted_history = []
        for msg in history[-10:]:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            formatted_history.append({'role': role, 'content': content})
        
        print(f"💾 Loaded {len(formatted_history)} previous messages")
        return {"conversation_history": formatted_history}
    
    def _is_continuation_query(self, text: str, history: List[Dict]) -> bool:
        """
        IMPROVED: Check if this is a continuation of previous conversation.
        Returns True if user is responding to a previous question/instruction.
        """
        # If no history, can't be continuation
        if not history or len(history) < 2:
            return False
        
        text_lower = text.lower().strip()
        
        # Very short responses are likely continuations
        word_count = len(text_lower.split())
        
        if word_count <= 5:  # Increased threshold for safety
            continuation_keywords = [
                # Bengali
                'tarpor', 'erpor', 'tar por', 'er por', 'pore', 'tarpore',
                'hyan', 'hoye gelo', 'hoeche', 'korchi', 'korechi', 'gelo',
                'na', 'hoini', 'hoyni', 'karchena', 'ache', 'nei',
                # Hindi  
                'han', 'haan', 'ho gaya', 'kar diya', 'kiya', 'theek', 'thik',
                'nahi', 'nahin', 'hua',
                # English
                'next', 'done', 'yes', 'okay', 'ok', 'completed', 'finished',
                'no', 'nope', 'not', 'working'
            ]
            
            if any(kw in text_lower for kw in continuation_keywords):
                # Check if last message was asking for action
                last_assistant_msg = None
                for msg in reversed(history):
                    if msg.get('role') == 'assistant':
                        last_assistant_msg = msg.get('content', '')
                        break
                
                if last_assistant_msg and ('Step' in last_assistant_msg or '?' in last_assistant_msg):
                    return True
        
        return False
    
    def generate_response(self, state: ChatState) -> Dict[str, Any]:
        """
        Generate response using LLM with tool calling.
        FIXED: Better continuation detection + context passing.
        """
        
        print(f"\n{'='*70}")
        print(f"🎯 GENERATING RESPONSE")
        print(f"Language: {state['language']}")
        print(f"Troubleshooting: {state['is_troubleshooting']}")
        print(f"{'='*70}\n")
        
        # Check if this is a continuation query
        is_continuation = self._is_continuation_query(
            state["user_input"], 
            state.get("conversation_history", [])
        )
        
        # Build messages with system prompt
        messages = [
            SystemMessage(content=SYSTEM_PROMPT)
        ]
        
        # Add conversation history with better formatting
        for msg in state.get("conversation_history", []):
            if msg['role'] == 'user':
                messages.append(HumanMessage(content=msg['content']))
            else:
                messages.append(AIMessage(content=msg['content']))
        
        # Add current query with continuation hint if needed
        if is_continuation and len(state.get("conversation_history", [])) >= 2:
            print("⭐ CONTINUATION DETECTED - Using context without new tool call")
            context_hint = (
                f"\n\n[SYSTEM NOTE: User said '{state['user_input']}' - this is a continuation response. "
                f"Look at the conversation history above to understand the current context. "
                f"Continue the troubleshooting or answer from where you left off. "
                f"DO NOT call the tool again. Just continue with the next step.]"
            )
            messages.append(HumanMessage(content=state["user_input"] + context_hint))
        else:
            print("🆕 NEW QUERY - Will use tool if needed")
            messages.append(HumanMessage(content=state["user_input"]))
        
        try:
            # For continuation queries, skip tool and use direct LLM
            if is_continuation and len(state.get("conversation_history", [])) >= 2:
                print("📝 Generating continuation response directly...")
                response = self.llm.invoke(messages)
                response_text = self._extract_response_text(response)
            else:
                # Bind the tool to LLM (like n8n's AI Agent)
                llm_with_tools = self.llm.bind_tools([self.vector_tool])
                
                # First call - LLM decides to use tool
                print("📤 Sending to LLM with tool access...")
                response = llm_with_tools.invoke(messages)
                
                # Check if LLM wants to use the tool
                if hasattr(response, 'tool_calls') and response.tool_calls:
                    tool_call = response.tool_calls[0]
                    print(f"🔧 LLM requested tool: {tool_call['name']}")
                    
                    # Extract query from tool call
                    query = self._extract_tool_query(tool_call, state["user_input"])
                    print(f"🔍 Extracted query: '{query}'")
                    
                    # Execute tool
                    tool_result = self.vector_tool.func(query)
                    
                    # Add tool result to messages
                    messages.append(response)
                    
                    # Create tool message
                    tool_message = ToolMessage(
                        content=f"Retrieved information:\n{tool_result}\n\nNow provide your answer to the user in {state['language']}.",
                        tool_call_id=tool_call.get('id', 'tool_call_1')
                    )
                    messages.append(tool_message)
                    
                    # Second call - LLM generates final response
                    print("📤 Sending tool results back to LLM...")
                    final_response = self.llm.invoke(messages)
                    response_text = self._extract_response_text(final_response)
                else:
                    # No tool needed
                    response_text = self._extract_response_text(response)
            
            print(f"✅ Generated response: {len(response_text)} chars\n")
            print(f"{'='*70}\n")
            
            return {"response": response_text}
            
        except Exception as e:
            print(f"❌ Generation error: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "response": self.formatter.format_fallback_response(state["language"])
            }
    
    def _extract_tool_query(self, tool_call: Dict, fallback_query: str) -> str:
        """
        Extract query from tool call arguments.
        Handles various argument structures.
        """
        if 'args' in tool_call and isinstance(tool_call['args'], dict):
            args = tool_call['args']
            
            # Try different possible key names
            query = (
                args.get('query') or
                args.get('input') or
                args.get('text') or
                args.get('search_query') or
                args.get('question')
            )
            
            # If still no query, check for any string value
            if not query:
                for key, value in args.items():
                    if isinstance(value, str) and len(value) > 3:
                        query = value
                        break
            
            if query:
                return query
        
        # Fallback to original user input
        print(f"⚠️ Could not extract query from tool call, using original: '{fallback_query}'")
        return fallback_query
    
    def _extract_response_text(self, response) -> str:
        """
        Extract text from LLM response.
        Handles both string and structured responses.
        """
        if isinstance(response, str):
            return response.strip()
        elif hasattr(response, 'content'):
            content = response.content
            # Handle list content
            if isinstance(content, list):
                text_parts = []
                for item in content:
                    if isinstance(item, dict) and 'text' in item:
                        text_parts.append(item['text'])
                    elif isinstance(item, str):
                        text_parts.append(item)
                    elif hasattr(item, 'text'):
                        text_parts.append(item.text)
                return '\n'.join(text_parts).strip()
            else:
                return str(content).strip()
        else:
            return str(response).strip()
    
    def save_memory(self, state: ChatState) -> Dict[str, Any]:
        """Save to memory"""
        self.memory.add_message("user", state["user_input"])
        self.memory.add_message("assistant", state["response"])
        print("💾 Saved to memory\n")
        return {}
    
    def process_query(self, user_input: str) -> str:
        """Main processing method"""
        
        print(f"\n{'#'*70}")
        print(f"NEW QUERY: {user_input}")
        print(f"{'#'*70}\n")
        
        initial_state = ChatState(
            user_input=user_input,
            language="english",
            conversation_history=[],
            retrieved_context="",
            response="",
            is_troubleshooting=False,
            current_step=0
        )
        
        try:
            final_state = self.workflow.invoke(initial_state)
            
            print(f"{'#'*70}")
            print(f"QUERY COMPLETED")
            print(f"Response length: {len(final_state['response'])} characters")
            print(f"{'#'*70}\n")
            
            return final_state["response"]
            
        except Exception as e:
            print(f"\n❌ WORKFLOW ERROR: {e}\n")
            import traceback
            traceback.print_exc()
            
            language = self.formatter.detect_language(user_input)
            return self.formatter.format_fallback_response(language)

import json
from typing import List, Dict, Any
import redis
from datetime import datetime
from config.settings import settings


class RedisMemoryManager:
    """Manages conversation memory using Redis."""
    
    def __init__(self, session_id: str = "default"):
        self.session_id = session_id
        self.key = f"chat:{session_id}:messages"
        
        try:
            self.redis_client = redis.Redis.from_url(
                settings.redis_url,
                decode_responses=True
            )
            self.redis_client.ping()
            print(f"✅ Redis connected for session: {session_id}")
        except:
            print("❌ Redis not available, using in-memory storage")
            self.redis_client = None
            self.memory_storage = []
    
    def add_message(self, role: str, content: str):
        """Add message to conversation history."""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        if self.redis_client:
            self.redis_client.rpush(self.key, json.dumps(message))
            # Keep only last N messages
            count = self.redis_client.llen(self.key)
            if count > settings.max_memory_items * 2:
                self.redis_client.ltrim(self.key, -settings.max_memory_items * 2, -1)
        else:
            self.memory_storage.append(message)
            if len(self.memory_storage) > settings.max_memory_items * 2:
                self.memory_storage = self.memory_storage[-settings.max_memory_items * 2:]
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get conversation history."""
        if self.redis_client:
            messages_json = self.redis_client.lrange(self.key, 0, -1)
            return [json.loads(msg) for msg in messages_json]
        else:
            return self.memory_storage
    
    def format_history_as_context(self, n_messages: int = 5) -> str:
        """Format conversation history as context."""
        messages = self.get_conversation_history()[-n_messages:]
        
        if not messages:
            return ""
        
        context_lines = []
        for msg in messages:
            role = msg.get("role", "unknown").capitalize()
            content = msg.get("content", "")
            context_lines.append(f"{role}: {content}")
        
        return "\n".join(context_lines)
    
    def clear_memory(self):
        """Clear conversation memory."""
        if self.redis_client:
            self.redis_client.delete(self.key)
        else:
            self.memory_storage = []
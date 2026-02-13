# config/settings.py - OPTIMIZED CONFIGURATION
"""
Configuration matching n8n's successful setup.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings optimized for accuracy"""
    
    # === REQUIRED API KEYS ===
    google_api_key: str
    supabase_url: str
    supabase_key: str
    supabase_service_role_key: str

    # === SPEECHMATICS (STT/TTS) ===
    speechmatics_api_key: str
    speechmatics_region: str         # eu or us
    speechmatics_tts_voice: str    # default; we can change later

    # === VOICE MODE (OPTION 1: without Supabase) ===
    voice_use_chat_endpoint: bool = False
    
    # === MODEL CONFIGURATION ===
    # Match your n8n setup EXACTLY
    embedding_model: str = "models/gemini-embedding-001"
    chat_model: str = "gemini-2.5-pro"  # CRITICAL: Must match n8n exactly
    
    # === TEMPERATURE SETTINGS ===
    # CRITICAL: Use 0 for consistency (like n8n)
    chat_temperature: float = 0.0
    
    # === DATABASE SETTINGS ===
    supabase_table_name: str = "it_documents"
    supabase_match_function: str = "match_it_documents"
    
    # === REDIS MEMORY ===
    redis_url: str = "redis://default:q8JeQQWAr4KajInjWxithjlYMLNXdrVu@redis-19558.c251.east-us-mz.azure.cloud.redislabs.com:19558"
    max_memory_items: int = 5  # Last 5 exchanges (10 messages) - matching your logs
    
    # === RETRIEVAL SETTINGS ===
    # Get more documents for better context (like n8n)
    retrieval_top_k: int = 15  # Matching your successful retrieval
    
    # === DOCUMENT PROCESSING ===
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # === TOOL CONFIGURATION ===
    # Enable tool use (critical for n8n-style retrieval)
    use_tools: bool = True
    tool_choice: str = "auto"
    
    # === CONTINUATION DETECTION ===
    # Enable better continuation handling
    enable_smart_continuation: bool = True
    continuation_max_tokens: int = 20  # Queries under this are likely continuations
    
    # === LOGGING ===
    log_level: str = "INFO"
    debug_mode: bool = True  # Enable for better debugging
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


# Single global instance
settings = Settings()


# === VALIDATION ===
def validate_settings():
    """Validate critical settings"""
    errors = []
    warnings = []
    
    if not settings.google_api_key:
        errors.append("Missing GOOGLE_API_KEY")
    
    if not settings.supabase_url:
        errors.append("Missing SUPABASE_URL")
    
    if not settings.supabase_service_role_key:
        errors.append("Missing SUPABASE_SERVICE_ROLE_KEY")
    
    # Check model compatibility
    if settings.chat_temperature != 0.0:
        warnings.append("Temperature is not 0.0 - may affect consistency")
    
    if settings.chat_model not in ["gemini-2.5-pro", "gemini-2.0-flash-exp"]:
        warnings.append(f"Unusual model: {settings.chat_model}")
    
    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")
    
    if warnings:
        print("⚠️  Configuration warnings:")
        for warning in warnings:
            print(f"  - {warning}")
    
    print("✅ Configuration validated successfully")
    print(f"📊 Using model: {settings.chat_model}")
    print(f"🌡️  Temperature: {settings.chat_temperature}")
    print(f"💾 Memory: Last {settings.max_memory_items} exchanges")


# Validate on import
try:
    validate_settings()
except Exception as e:
    print(f"⚠️  Configuration warning: {e}")
    print("Some features may not work correctly.")

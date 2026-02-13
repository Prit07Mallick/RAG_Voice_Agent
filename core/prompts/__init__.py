# core/prompts/__init__.py
from .system_prompt import SYSTEM_PROMPT, DOCUMENT_LINKS, FALLBACK_CONTACTS
from .vector_db_prompt import VECTOR_DB_PROMPT, SEARCH_STRATEGIES
from .tone_library import TONE_LIBRARY, detect_tone_from_query, get_tone_phrase
from .response_formatter import ResponseFormatter
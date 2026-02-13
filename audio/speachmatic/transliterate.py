# audio/transliterate.py
from __future__ import annotations

from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

def to_tts_text(text: str, language: str) -> str:
    """
    Convert non-English scripts to a roman/phonetic form so English TTS voice can read it.
    Keeps English as-is.

    language values expected: english / bengali / hindi (from your backend)
    """
    t = (text or "").strip()
    lang = (language or "").lower().strip()

    if not t:
        return ""

    # English: keep unchanged
    if "english" in lang or lang in ("en", "en-us", "en-gb"):
        return t

    # Bengali script -> ITRANS romanization (readable by English voice)
    if "bengali" in lang or lang in ("bn", "bn-in"):
        try:
            return transliterate(t, sanscript.BENGALI, sanscript.ITRANS)
        except Exception:
            return t  # fallback

    # Hindi/Devanagari -> ITRANS romanization
    if "hindi" in lang or lang in ("hi", "hi-in"):
        try:
            return transliterate(t, sanscript.DEVANAGARI, sanscript.ITRANS)
        except Exception:
            return t

    # Unknown: no change
    return t

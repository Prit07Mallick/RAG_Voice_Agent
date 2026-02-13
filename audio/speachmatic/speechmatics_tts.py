# audio/speachmatic/speechmatics_tts.py
from __future__ import annotations

import httpx
from typing import Optional

from config.settings import settings


class SpeechmaticsTTSError(Exception):
    pass


def _endpoint_for_voice(voice: str) -> str:
    # Speechmatics TTS endpoint pattern
    return f"https://preview.tts.speechmatics.com/generate/{voice}"


def _pick_voice_for_language(language: Optional[str]) -> Optional[str]:
    """
    We cannot fetch Speechmatics voice catalog due to DNS issue.
    So we do a SAFE thing:
    - English: allow default voice (sarah)
    - Bengali/Hindi: DO NOT force 'sarah' (let server-side default or language routing handle it)
    """
    l = (language or "").strip().lower()
    if not l:
        return None

    if l in ("english", "en", "en-us", "en-gb"):
        return (settings.speechmatics_tts_voice or "sarah").strip()

    if l in ("bengali", "bn", "bn-in", "hindi", "hi", "hi-in"):
        # IMPORTANT: don't force English voice
        return None

    return None


async def speechmatics_tts_wav(
    text: str,
    voice: Optional[str] = None,
    language: Optional[str] = None,
    timeout_s: float = 30.0,
) -> bytes:
    """
    Generate TTS audio from Speechmatics.
    Returns: WAV bytes
    """
    api_key = (settings.speechmatics_api_key or "").strip()
    if not api_key:
        raise SpeechmaticsTTSError("SPEECHMATICS_API_KEY not set")

    t = (text or "").strip()
    if not t:
        raise SpeechmaticsTTSError("Empty text provided for TTS")

    # ✅ Required change:
    # If caller passed voice, respect it.
    # Else choose voice by detected language.
    chosen_voice = (voice or _pick_voice_for_language(language) or "").strip()

    # If still empty, fall back to settings voice ONLY for English.
    if not chosen_voice:
        # last resort: don't force sarah for non-english;
        # but if we absolutely must pick something, keep it empty and use default endpoint?
        # preview endpoint requires /generate/{voice}, so we must pick one.
        # We keep 'sarah' as emergency fallback.
        chosen_voice = (settings.speechmatics_tts_voice or "sarah").strip()

    url = _endpoint_for_voice(chosen_voice)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "audio/wav",
    }

    # ✅ Required change:
    # pass a language hint if available (many TTS APIs support this field)
    payload = {"text": t}
    if language:
        payload["language"] = language  # harmless if ignored

    async with httpx.AsyncClient(timeout=timeout_s) as client:
        resp = await client.post(url, headers=headers, json=payload)

    if resp.status_code != 200:
        raise SpeechmaticsTTSError(
            f"TTS failed: HTTP {resp.status_code} | {resp.text[:300]}"
        )

    return resp.content

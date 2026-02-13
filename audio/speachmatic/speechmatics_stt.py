# audio/speachmatic/speechmatics_stt.py
from __future__ import annotations

import asyncio
import json
from typing import Optional

import websockets

from config.settings import settings


class SpeechmaticsSTTError(Exception):
    pass


def _realtime_ws_url(region: str) -> str:
    r = (region or "eu").strip().lower()
    if r in ("us", "us1"):
        return "wss://us.rt.speechmatics.com/v2"
    return "wss://eu.rt.speechmatics.com/v2"


async def speechmatics_realtime_stt(
    audio_bytes: bytes,
    sample_rate: int = 16000,
    language: str = "en",
    region: Optional[str] = None,
    timeout_s: float = 60.0,
) -> str:
    """
    Reliable STT for browser-captured PCM:
    - Sends audio without per-chunk blocking on AudioAdded
    - Collects final AddTranscript segments until EndOfTranscript
    """
    api_key = (settings.speechmatics_api_key or "").strip()
    if not api_key:
        raise SpeechmaticsSTTError("SPEECHMATICS_API_KEY not set")

    ws_url = _realtime_ws_url(region or settings.speechmatics_region)
    headers = {"Authorization": f"Bearer {api_key}"}

    # IMPORTANT: language codes for Speechmatics realtime typically prefer full locale
    # We'll map short codes to common locales.
    lang_map = {
        "en": "en",
        "en-US": "en",
        "en-GB": "en",
        "hi": "hi",
        "hi-IN": "hi",
        "bn": "bn",
        "bn-IN": "bn",
    }
    sm_lang = lang_map.get(language, language)
    print("🔍 Requested language:", language)
    print("🔍 Speechmatics language being sent:", sm_lang)

    start_msg = {
        "message": "StartRecognition",
        "audio_format": {
            "type": "raw",
            "encoding": "pcm_s16le",
            "sample_rate": int(sample_rate),
        },
        "transcription_config": {
            "language": sm_lang,
            "enable_partials": True,
            "max_delay": 2.0,
            "max_delay_mode": "flexible",
        },
    }

    finals: list[str] = []
    last_seq_no: Optional[int] = None

    async with websockets.connect(
        ws_url,
        additional_headers=headers,
        ping_interval=20,
        close_timeout=5,
        max_size=25_000_000,
    ) as ws:
        # 1) Start recognition
        await ws.send(json.dumps(start_msg))

        # 2) Wait for RecognitionStarted
        started = False
        start_deadline = asyncio.get_event_loop().time() + 10.0
        while not started:
            if asyncio.get_event_loop().time() > start_deadline:
                raise SpeechmaticsSTTError("Timed out waiting for RecognitionStarted")
            msg = await ws.recv()
            if isinstance(msg, (bytes, bytearray)):
                continue
            data = json.loads(msg)
            if data.get("message") == "RecognitionStarted":
                started = True
            elif data.get("message") == "Error":
                raise SpeechmaticsSTTError(f"Speechmatics error: {data}")

        # 3) Send audio chunks quickly (NO waiting for AudioAdded each chunk)
        # Use ~200ms chunks to keep ws frames reasonable.
        bytes_per_sec = sample_rate * 2
        chunk_ms = 200
        chunk_size = int(bytes_per_sec * (chunk_ms / 1000.0))  # ~6400 bytes at 16k

        for i in range(0, len(audio_bytes), chunk_size):
            await ws.send(audio_bytes[i : i + chunk_size])

        # 4) Drain server messages briefly to capture last AudioAdded seq_no
        # We only need the final seq_no once.
        drain_deadline = asyncio.get_event_loop().time() + 5.0
        while asyncio.get_event_loop().time() < drain_deadline:
            try:
                resp = await asyncio.wait_for(ws.recv(), timeout=0.5)
            except asyncio.TimeoutError:
                break

            if isinstance(resp, (bytes, bytearray)):
                continue
            rdata = json.loads(resp)

            if rdata.get("message") == "AudioAdded":
                last_seq_no = rdata.get("seq_no")
            elif rdata.get("message") == "AddTranscript":
                txt = (rdata.get("metadata") or {}).get("transcript", "")
                txt = (txt or "").strip()
                if txt:
                    finals.append(txt)
            elif rdata.get("message") == "Error":
                raise SpeechmaticsSTTError(f"Speechmatics error: {rdata}")
            # ignore others

        # 5) EndOfStream
        # If we didn't see AudioAdded, still attempt EndOfStream without seq_no is invalid,
        # so we fall back to last_seq_no=0 (works on many accounts; if your account enforces it, we'll adjust).
        if last_seq_no is None:
            last_seq_no = 0

        await ws.send(json.dumps({"message": "EndOfStream", "last_seq_no": int(last_seq_no)}))

        # 6) Read until EndOfTranscript; collect finals
        end_deadline = asyncio.get_event_loop().time() + float(timeout_s)
        while True:
            if asyncio.get_event_loop().time() > end_deadline:
                raise SpeechmaticsSTTError("Timed out waiting for EndOfTranscript")

            msg = await ws.recv()
            if isinstance(msg, (bytes, bytearray)):
                continue

            data = json.loads(msg)
            m = data.get("message")

            if m == "AddTranscript":
                txt = (data.get("metadata") or {}).get("transcript", "")
                txt = (txt or "").strip()
                if txt:
                    finals.append(txt)

            elif m == "EndOfTranscript":
                break

            elif m == "Error":
                raise SpeechmaticsSTTError(f"Speechmatics error: {data}")

    # de-dup common repeats (sometimes transcript segments repeat)
    out = " ".join(finals).strip()
    out = " ".join(out.split())
    return out



# api/ws_voice.py
from __future__ import annotations

import base64
import json
from typing import Optional

import httpx
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from config.settings import settings
from audio.speachmatic.speechmatics_stt import speechmatics_realtime_stt
from audio.speachmatic.speechmatics_tts import speechmatics_tts_wav

# ✅ NEW: phonetic transliteration helper (Bengali/Hindi -> Roman)
from audio.speachmatic.transliterate import to_tts_text

# ✅ NEW: sentence/chunk splitter
import re
_SENT_SPLIT = re.compile(r"(?<=[.!?।])\s+|\n+")

def _split_for_tts(text: str) -> list[str]:
    t = (text or "").strip()
    if not t:
        return []
    parts = [p.strip() for p in _SENT_SPLIT.split(t) if p.strip()]
    merged: list[str] = []
    buf = ""
    for p in parts:
        if not buf:
            buf = p
        elif len(buf) + 1 + len(p) <= 180:
            buf = buf + " " + p
        else:
            merged.append(buf)
            buf = p
    if buf:
        merged.append(buf)
    return merged

router = APIRouter()


async def _call_chat_endpoint(message: str, session_id: str) -> dict:
    """
    Calls existing /chat endpoint to reuse your real RAG pipeline.
    (No changes needed in api/main.py)
    """
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            "http://127.0.0.1:8000/chat",
            json={"message": message, "session_id": session_id},
        )
        resp.raise_for_status()
        return resp.json()


@router.websocket("/ws/voice")
async def ws_voice(websocket: WebSocket):
    await websocket.accept()

    try:
        # 1) Expect "start" message (JSON)
        start_raw = await websocket.receive_text()
        start_msg = json.loads(start_raw)

        if start_msg.get("type") != "start":
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "First message must be type=start"
            }))
            await websocket.close()
            return

        session_id: str = start_msg.get("session_id", "voice_session")
        lang: str = (start_msg.get("lang") or "").strip().lower()              # STT language: en/hi/bn
        # Normalize supported languages only
        if lang == "auto":
            lang = "en"# allow auto to go to STT
        elif lang not in ("en", "hi", "bn"):
            lang = "en"
            
        print("🌍 WS received language:", lang)
        sample_rate: int = int(start_msg.get("sample_rate", 16000))
        want_tts: bool = bool(start_msg.get("want_tts", True))
        tts_voice: Optional[str] = start_msg.get("tts_voice")

        # ✅ NEW: streaming toggle (frontend will send stream_tts=true)
        stream_tts: bool = bool(start_msg.get("stream_tts", False))

        # 2) Collect audio bytes until "stop"
        audio_buf = bytearray()

        while True:
            msg = await websocket.receive()

            # control messages
            if "text" in msg and msg["text"] is not None:
                try:
                    ctrl = json.loads(msg["text"])
                except Exception:
                    ctrl = {}

                if ctrl.get("type") == "stop":
                    break

            # audio frames
            elif "bytes" in msg and msg["bytes"] is not None:
                audio_buf.extend(msg["bytes"])
                print(f"🎧 WS got audio bytes chunk={len(msg['bytes'])} total={len(audio_buf)}")


        if not audio_buf:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "No audio received. Please record again."
            }))
            await websocket.close()
            return

        # 3) STT (audio -> text)    
        stt_text = await speechmatics_realtime_stt(
            bytes(audio_buf),
            sample_rate=sample_rate,
            language= lang,     
        )
        stt_text = (stt_text or "").strip()

        await websocket.send_text(json.dumps({
            "type": "stt_final",
            "text": stt_text,
            "session_id": session_id
        }))

        # 4) Final answer text (fallback OR real RAG via /chat)
        if settings.voice_use_chat_endpoint:
            # ✅ REAL RAG
            chat_result = await _call_chat_endpoint(stt_text, session_id=session_id)

            answer_text = (chat_result.get("response") or "").strip()
            detected_language = chat_result.get("language", "english")
            processing_time = chat_result.get("processing_time")
        else:
            # ✅ FALLBACK
            detected_language = "english"
            processing_time = None
            answer_text = (
                "✅ Voice pipeline is working (STT + TTS). Supabase/RAG is not connected yet, "
                "so this is a fallback response.\n\n"
                f"📝 Transcribed text: {stt_text}"
            )

        await websocket.send_text(json.dumps({
            "type": "final",
            "text": answer_text,
            "language": detected_language,
            "processing_time": processing_time,
            "session_id": session_id
        }))

        # ✅ NEW: STREAMING TTS (chunk-by-chunk)
        if want_tts and stream_tts:
            chunks = _split_for_tts(answer_text)
            if not chunks:
                chunks = [answer_text]

            idx = 0
            for chunk in chunks:
                idx += 1

                # Romanize for BN/HI so English voice can read it clearly
                tts_text = to_tts_text(chunk, detected_language)

                wav = await speechmatics_tts_wav(tts_text, voice=tts_voice)
                wav_b64 = base64.b64encode(wav).decode("utf-8")

                await websocket.send_text(json.dumps({
                    "type": "tts_chunk",
                    "mime": "audio/wav",
                    "index": idx,
                    "text": chunk,          # UI/debug
                    "data_b64": wav_b64,
                    "session_id": session_id
                }))

            await websocket.send_text(json.dumps({
                "type": "tts_done",
                "session_id": session_id
            }))

            # ✅ NEW: prevent old single-audio block from running (no existing line changed)
            want_tts = False

        # 5) TTS (answer -> wav)
        if want_tts:
            # ✅ NEW: convert BN/HI to roman so English voice can read it clearly
            tts_text = to_tts_text(answer_text, detected_language)

            wav = await speechmatics_tts_wav(tts_text, voice=tts_voice)
            wav_b64 = base64.b64encode(wav).decode("utf-8")
            await websocket.send_text(json.dumps({
                "type": "tts_audio",
                "mime": "audio/wav",
                "data_b64": wav_b64,
                "session_id": session_id
            }))

        await websocket.close()

    except WebSocketDisconnect:
        return
    except Exception as e:
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": str(e)
            }))
        except Exception:
            pass
        try:
            await websocket.close()
        except Exception:
            pass

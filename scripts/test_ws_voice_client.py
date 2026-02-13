# scripts/test_ws_voice_client.py
import asyncio
import json
import wave
import websockets

WS_URL = "ws://127.0.0.1:8000/ws/voice"


def wav_to_pcm16le_bytes(path: str) -> tuple[bytes, int]:
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        pcm = wf.readframes(wf.getnframes())
    return pcm, sr


async def main():
    pcm, sr = wav_to_pcm16le_bytes("speechmatics_test.wav")

    async with websockets.connect(WS_URL) as ws:
        await ws.send(json.dumps({
            "type": "start",
            "session_id": "frontend_voice",
            "lang": "en",
            "sample_rate": sr,
            "want_tts": True
        }))

        # send audio as one chunk (ok for test)
        await ws.send(pcm)

        await ws.send(json.dumps({"type": "stop"}))

        while True:
            try:
                msg = await ws.recv()
            except websockets.exceptions.ConnectionClosed:
                break
            print("SERVER:", msg[:200] + ("..." if len(msg) > 200 else ""))


if __name__ == "__main__":
    asyncio.run(main())

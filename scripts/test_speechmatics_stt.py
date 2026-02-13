# scripts/test_speechmatics_stt.py
import asyncio
import wave

from audio.speachmatic.speechmatics_stt import speechmatics_realtime_stt


def wav_to_pcm16le_bytes(path: str) -> tuple[bytes, int]:
    with wave.open(path, "rb") as wf:
        assert wf.getnchannels() == 1, "WAV must be mono"
        assert wf.getsampwidth() == 2, "WAV must be 16-bit"
        sr = wf.getframerate()
        pcm = wf.readframes(wf.getnframes())
    return pcm, sr


async def main():
    pcm, sr = wav_to_pcm16le_bytes("speechmatics_test.wav")
    text = await speechmatics_realtime_stt(pcm, sample_rate=sr, language="en")
    print("TRANSCRIPT =", text)


if __name__ == "__main__":
    asyncio.run(main())

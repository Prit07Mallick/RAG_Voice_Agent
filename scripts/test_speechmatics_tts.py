import asyncio
from audio.speachmatic.speechmatics_tts import speechmatics_tts_wav


async def main():
    wav_bytes = await speechmatics_tts_wav("Hello. This is a Speechmatics TTS test.")
    with open("speechmatics_test.wav", "wb") as f:
        f.write(wav_bytes)
    print("✅ Saved WAV: speechmatics_test.wav", len(wav_bytes), "bytes")


if __name__ == "__main__":
    asyncio.run(main())

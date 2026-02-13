import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import sounddevice as sd
import numpy as np

from audio.speachmatic.speechmatics_stt import speechmatics_realtime_stt


SAMPLE_RATE = 16000
DURATION = 5  # seconds


def record_audio():
    print(f"\n🎙 Speak now... ({DURATION} seconds)")
    recording = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16"
    )
    sd.wait()
    print("✅ Recording complete")
    return recording.tobytes()


async def run_live_test(language):
    audio_bytes = record_audio()

    result = await speechmatics_realtime_stt(
        audio_bytes=audio_bytes,
        sample_rate=SAMPLE_RATE,
        language=language
    )

    print("\n📝 TRANSCRIPT:")
    print(result)


if __name__ == "__main__":
    lang = input("Enter language (en / bn / hi): ").strip()
    asyncio.run(run_live_test(lang))


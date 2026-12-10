import numpy as np
from faster_whisper import WhisperModel

# "small" runs fast on CPU (int8) and handles Hindi + English code-switching accurately.
# Swap to "medium" if deploying on a GPU instance.
MODEL_SIZE = "small"
model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")


def transcribe_pcm_chunk(pcm_bytes: bytes) -> tuple[str, str]:
    """
    Converts raw 16kHz 16-bit mono PCM bytes into text using Faster-Whisper.
    Returns (transcribed_text, detected_language).
    """
    if not pcm_bytes:
        return "", ""

    # Convert int16 PCM bytes to float32 normalized between -1.0 and 1.0
    audio_np = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0

    # Ignore near-silent chunks to prevent Whisper hallucinations
    if np.abs(audio_np).mean() < 0.005:
        return "", ""

    # task="transcribe" preserves original Hindi/English words rather than translating to English
    segments, info = model.transcribe(
        audio_np,
        beam_size=5,
        task="transcribe",
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=400),
    )

    text = " ".join(segment.text.strip() for segment in segments).strip()
    return text, info.language
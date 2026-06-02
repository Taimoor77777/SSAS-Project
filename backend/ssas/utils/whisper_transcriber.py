import os
import whisper

# Load Whisper model with error handling
try:
    model = whisper.load_model("base")  # free, runs locally
except Exception as e:
    print(f"[ERROR] Failed to load Whisper model: {e}")
    model = None

def transcribe_audio(file_path: str) -> str:
    """
    Takes a path to a WAV or M4A voice note.
    Returns the transcribed text as a string.
    Raises FileNotFoundError if the audio file doesn't exist.
    Raises RuntimeError if the Whisper model failed to load or transcription fails.
    """
    if model is None:
        raise RuntimeError("Whisper model is not loaded. Cannot transcribe.")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    supported_extensions = (".wav", ".m4a", ".mp3", ".flac", ".ogg", ".webm")
    if not file_path.lower().endswith(supported_extensions):
        raise ValueError(
            f"Unsupported audio format: {file_path}. "
            f"Supported: {', '.join(supported_extensions)}"
        )

    try:
        result = model.transcribe(file_path)
    except Exception as e:
        raise RuntimeError(f"Transcription failed for '{file_path}': {e}")

    text = result.get("text", "").strip()
    if not text:
        print(f"[WARNING] Transcription returned empty text for '{file_path}'")

    return text

# # Test it
# if __name__ == "__main__":
#     text = transcribe_audio("data/sample_remark.m4a")
#     print("Transcribed:", text)
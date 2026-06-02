from ssas.database.db import init_db
from ssas.utils.whisper_transcriber import transcribe_audio
from ssas.agents.signal_extractor import extract_signals
from ssas.scoring.rule_engine import score_all

def process_voice_note(audio_path: str, student_name: str):
    """
    Full pipeline: audio → transcription → signal extraction → scoring.
    Returns (remark, signals, scores) on success, or None on failure.
    """
    print(f"\nProcessing: {student_name}")
    print("-" * 40)

    # Step 1: transcribe
    print("Transcribing...")
    try:
        remark = transcribe_audio(audio_path)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"[ERROR] Transcription failed: {e}")
        return None
    print(f"Remark: {remark}")

    # Step 2: extract signals
    print("\nExtracting signals...")
    try:
        signals = extract_signals(remark)
    except (ValueError, RuntimeError) as e:
        print(f"[ERROR] Signal extraction failed: {e}")
        return None
    print(f"Signals: {signals}")

    # Step 3: score
    print("\nScoring...")
    try:
        scores = score_all(signals)
    except Exception as e:
        print(f"[ERROR] Scoring failed: {e}")
        return None
    for dim, val in scores.items():
        print(f"  {dim}: {val}")

    return remark, signals, scores

if __name__ == "__main__":
    try:
        init_db()
    except Exception as e:
        print(f"[FATAL] Could not initialize database: {e}")
        exit(1)

    result = process_voice_note("data/sample_remark.m4a", "Zain")
    if result:
        print("\nSSAS pipeline completed successfully.")
    else:
        print("\nSSAS pipeline failed. Check errors above.")
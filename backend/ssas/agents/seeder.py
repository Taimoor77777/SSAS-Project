import json

from ssas.database.db import get_supabase_client
from ssas.utils.whisper_transcriber import transcribe_audio
from ssas.utils.groq_llm import groq_chat_completion, parse_json_from_llm

BASELINE_PROMPT_FIELDS = """
You are extracting a soft skills BASELINE profile from a trainer's first impression remark.
This is not a session evaluation — it is a starting point.

Remark: "{remark}"

Return ONLY valid JSON with these fields:
{{
  "communication": "high/moderate/low/not_observed",
  "teamwork": "high/moderate/low/not_observed",
  "adaptability": "high/moderate/low/not_observed",
  "leadership": "high/moderate/low/not_observed",
  "emotional_intelligence": "high/moderate/low/not_observed",
  "critical_thinking": "high/moderate/low/not_observed",
  "creative_thinking": "high/moderate/low/not_observed",
  "notes": "one sentence summary"
}}
"""


def extract_baseline(remark: str) -> dict:
    prompt = BASELINE_PROMPT_FIELDS.format(remark=remark)
    raw_text = groq_chat_completion(prompt)
    return parse_json_from_llm(raw_text)


def save_baseline(student_id: str, baseline: dict):
    client = get_supabase_client()
    client.table("students").update({"baseline": baseline}).eq(
        "id", student_id
    ).execute()


def seed_student_from_audio(student_id: str, audio_path: str):
    print(f"\nSeeding student {student_id}...")
    remark = transcribe_audio(audio_path)
    print(f"Remark: {remark}")
    baseline = extract_baseline(remark)
    save_baseline(student_id, baseline)
    print(f"Baseline saved: {json.dumps(baseline, indent=2)}")
    return baseline


def seed_student_from_text(student_id: str, remark: str):
    """
    Use this if you want to type the remark instead of recording.
    Useful for testing.
    """
    print(f"\nSeeding student {student_id}...")
    baseline = extract_baseline(remark)
    save_baseline(student_id, baseline)
    print(f"Baseline saved: {json.dumps(baseline, indent=2)}")
    return baseline


if __name__ == "__main__":
    from ssas.agents.roster_importer import list_students

    students = list_students()
    if students:
        first = students[0]
        student_id, name, _ = first
        print(f"Seeding: {name} (id: {student_id})")
        seed_student_from_text(
            student_id,
            "Ahmed is confident when speaking but his arguments lack structure. "
            "He rarely listens to others and shows low adaptability when challenged.",
        )

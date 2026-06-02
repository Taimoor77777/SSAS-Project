import json
import uuid
from datetime import date
from ssas.database.db import get_supabase_client
from ssas.utils.whisper_transcriber import transcribe_audio
from ssas.agents.signal_extractor import extract_signals
from ssas.scoring.rule_engine import score_all

def create_session(session_type: str = "debate", notes: str = "") -> str:
    session_id = str(uuid.uuid4())[:8]
    client = get_supabase_client()
    client.table("sessions").insert({
        "session_id": session_id,
        "date": str(date.today()),
        "type": session_type,
        "notes": notes
    }).execute()
    print(f"Session created: {session_id}")
    return session_id

def score_student_audio(student_id: str, session_id: str, audio_path: str):
    remark = transcribe_audio(audio_path)
    return score_student_remark(student_id, session_id, remark)

def score_student_remark(student_id: str, session_id: str, remark: str):
    """
    Main function — takes a text remark and saves a full score record.
    """
    # Extract signals via LLM
    signals = extract_signals(remark)

    # Score via rule engine (no LLM involved here)
    scores = score_all(signals)

    # Save to database
    client = get_supabase_client()
    client.table("scores").insert({
        "student_id": student_id,
        "session_id": session_id,
        "raw_remark": remark,
        "signals": json.dumps(signals),
        "communication": scores["communication"],
        "teamwork": scores["teamwork"],
        "adaptability": scores["adaptability"],
        "leadership": scores["leadership"],
        "emotional_intelligence": scores["emotional_intelligence"],
        "critical_thinking": scores["critical_thinking"],
        "creative_thinking": scores["creative_thinking"],
        "overall": scores["overall"]
    }).execute()

    print(f"\nScored student {student_id} for session {session_id}")
    print(f"Overall: {scores['overall']} / 5")
    return scores

def get_student_scores(student_id: str) -> list:
    client = get_supabase_client()
    response = client.table("scores").select(
        "session_id, communication, teamwork, adaptability, leadership, emotional_intelligence, critical_thinking, creative_thinking, overall, sessions!inner(date, type)"
    ).eq("student_id", student_id).execute()
    
    rows = []
    for r in response.data:
        rows.append((
            r["session_id"],
            r["sessions"]["date"],
            r["sessions"]["type"],
            r["communication"],
            r["teamwork"],
            r["adaptability"],
            r["leadership"],
            r["emotional_intelligence"],
            r["critical_thinking"],
            r["creative_thinking"],
            r["overall"]
        ))
    rows.sort(key=lambda x: x[1]) # sort by date ASC
    return rows

# Test — simulate a full session for one student
if __name__ == "__main__":
    from ssas.agents.roster_importer import list_students

    students = list_students()
    if not students:
        print("No students found. Run the roster importer first.")
    else:
        session_id = create_session("debate", "Week 1 - Persuasive speaking")

        for student in students[:2]:  # test with first 2 students
            student_id, name, _ = student
            print(f"\nScoring: {name}")
            score_student_remark(
                student_id,
                session_id,
                f"{name} spoke twice during the session. "
                "Good energy and showed initiative but argument lacked evidence. "
                "Listened well to others and helped quieter members join in."
            )
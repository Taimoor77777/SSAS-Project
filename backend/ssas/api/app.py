# import os
# import tempfile
# from pathlib import Path

# from dotenv import load_dotenv
# from fastapi import FastAPI, File, HTTPException, UploadFile
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel

# from ssas.agents.progress_tracker import (
#     compute_delta,
#     compute_trainer_impact_score,
#     generate_narrative,
#     get_cohort_summary,
# )
# from ssas.agents.roster_importer import import_from_csv, import_from_pdf, list_students
# from ssas.agents.seeder import seed_student_from_text
# from ssas.agents.session_scorer import create_session, get_student_scores, score_student_remark
# from ssas.database.db import init_db

# _backend_root = Path(__file__).resolve().parents[2]
# load_dotenv(_backend_root / ".env")
# load_dotenv(_backend_root.parent / ".env")

# app = FastAPI(title="SSAS API")

# _origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").strip()
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=[o.strip() for o in _origins.split(",") if o.strip()],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# _SCORE_DIMS = [
#     "communication",
#     "teamwork",
#     "adaptability",
#     "leadership",
#     "emotional_intelligence",
#     "critical_thinking",
#     "creative_thinking",
# ]


# def _row_to_score_dict(row: tuple) -> dict:
#     # get_student_scores: session_id, date, type, 7 dims, overall
#     out = {
#         "sessionId": row[0],
#         "date": row[1],
#         "type": row[2],
#         "overall": row[10],
#     }
#     for i, dim in enumerate(_SCORE_DIMS):
#         out[dim] = row[3 + i]
#     return out


# @app.on_event("startup")
# def _startup():
#     init_db()


# @app.get("/cohort/summary")
# def cohort_summary():
#     rows = get_cohort_summary()
#     return [
#         {
#             "id": r["id"],
#             "name": r["name"],
#             "latestOverall": r["latest_overall"],
#             "improvement": r["improvement"],
#             "sessions": r["sessions"],
#         }
#         for r in rows
#     ]


# @app.get("/cohort/impact")
# def cohort_impact():
#     return {"score": compute_trainer_impact_score()}


# @app.get("/students")
# def students():
#     return [{"id": s[0], "name": s[1], "email": s[2] or ""} for s in list_students()]


# @app.get("/students/{student_id}/scores")
# def student_scores(student_id: str):
#     rows = get_student_scores(student_id)
#     return [_row_to_score_dict(r) for r in rows]


# @app.get("/students/{student_id}/delta")
# def student_delta(student_id: str):
#     return compute_delta(student_id)


# @app.get("/students/{student_id}/narrative")
# def student_narrative(student_id: str):
#     name = next((s[1] for s in list_students() if s[0] == student_id), "Student")
#     return generate_narrative(student_id, name)

# @app.get("/sessions")
# def get_all_sessions():
#     from ssas.database.db import get_supabase_client
#     client = get_supabase_client()
#     res = client.table("sessions").select("*").order("date", desc=True).execute()
#     return res.data

# @app.get("/sessions/{session_id}")
# def get_session(session_id: str):
#     from ssas.database.db import get_supabase_client
#     client = get_supabase_client()
#     res = client.table("sessions").select("*").eq("session_id", session_id).execute()
#     if not res.data:
#         raise HTTPException(status_code=404, detail="Session not found")
#     return res.data[0]


# class SessionCreate(BaseModel):
#     session_type: str = "debate"
#     notes: str = ""


# @app.post("/sessions")
# def post_session(body: SessionCreate):
#     sid = create_session(body.session_type, body.notes)
#     return {"session_id": sid}


# class ScoreBody(BaseModel):
#     student_id: str
#     remark: str


# @app.post("/sessions/{session_id}/score")
# def post_score(session_id: str, body: ScoreBody):
#     try:
#         scores = score_student_remark(body.student_id, session_id, body.remark)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e)) from e
#     except RuntimeError as e:
#         raise HTTPException(status_code=502, detail=str(e)) from e
#     return scores


# class SeedBody(BaseModel):
#     remark: str


# @app.post("/students/{student_id}/seed")
# def post_seed(student_id: str, body: SeedBody):
#     try:
#         seed_student_from_text(student_id, body.remark)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e)) from e
#     except RuntimeError as e:
#         raise HTTPException(status_code=502, detail=str(e)) from e
#     return {"ok": True}


# @app.post("/roster/import")
# async def roster_import(file: UploadFile = File(...)):
#     suffix = Path(file.filename or "").suffix.lower()
#     if suffix not in (".csv", ".pdf"):
#         raise HTTPException(status_code=400, detail="Only .csv and .pdf are supported.")

#     data = await file.read()
#     tmp_path = None
#     try:
#         with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
#             tmp.write(data)
#             tmp_path = tmp.name
#         if suffix == ".csv":
#             import_from_csv(tmp_path)
#         else:
#             import_from_pdf(tmp_path)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e)) from e
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e)) from e
#     finally:
#         if tmp_path:
#             try:
#                 os.unlink(tmp_path)
#             except OSError:
#                 pass

#     students = [{"id": s[0], "name": s[1], "email": s[2] or ""} for s in list_students()]
#     return {"students": students}


import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ── Load .env ─────────────────────────────────────────────────
_backend_root = Path(__file__).resolve().parent
load_dotenv(_backend_root / ".env")
load_dotenv(_backend_root.parent / ".env")

# ── Imports — after env is loaded ─────────────────────────────
from ssas.agents.progress_tracker import (
    compute_delta,
    compute_trainer_impact_score,
    generate_narrative,
    get_cohort_summary,
)
from ssas.agents.nl_query_agent import ask as nl_ask
from ssas.agents.roster_importer import import_from_csv, import_from_pdf, list_students
from ssas.agents.seeder import seed_student_from_text
from ssas.agents.session_scorer import create_session, get_student_scores, score_student_remark
from ssas.database.db import get_supabase_client

# ── App ───────────────────────────────────────────────────────
app = FastAPI(title="SSAS API")

_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").strip()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_SCORE_DIMS = [
    "communication",
    "teamwork",
    "adaptability",
    "leadership",
    "emotional_intelligence",
    "critical_thinking",
    "creative_thinking",
]


# ── Helpers ───────────────────────────────────────────────────
def _row_to_score_dict(row: tuple) -> dict:
    # get_student_scores returns:
    # 0:session_id, 1:date, 2:type, 3-9:7 dims, 10:overall
    out = {
        "sessionId": row[0],
        "date":      str(row[1]),
        "type":      row[2],
        "overall":   round(float(row[10]), 2) if row[10] is not None else None,
    }
    for i, dim in enumerate(_SCORE_DIMS):
        val = row[3 + i]
        out[dim] = round(float(val), 2) if val is not None else None
    return out


def _get_student_name(student_id: str) -> str:
    students = list_students()
    return next((s[1] for s in students if s[0] == student_id), "Student")


# ── Startup ───────────────────────────────────────────────────
@app.on_event("startup")
def _startup():
    # Verify Supabase connection on boot
    try:
        client = get_supabase_client()
        client.table("students").select("id").limit(1).execute()
        print("✅ Supabase connected")
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")


# ══════════════════════════════════════════════════════════════
# COHORT
# ══════════════════════════════════════════════════════════════
@app.get("/cohort/summary")
def cohort_summary():
    rows = get_cohort_summary()
    return [
        {
            "id":            r["id"],
            "name":          r["name"],
            "latestOverall": r["latest_overall"],
            "improvement":   r["improvement"],
            "sessions":      r["sessions"],
        }
        for r in rows
    ]


@app.get("/cohort/impact")
def cohort_impact():
    return {"score": compute_trainer_impact_score()}


# ══════════════════════════════════════════════════════════════
# STUDENTS
# ══════════════════════════════════════════════════════════════
@app.get("/students")
def get_students():
    return [
        {"id": s[0], "name": s[1], "email": s[2] or ""}
        for s in list_students()
    ]


@app.get("/students/{student_id}/scores")
def student_scores(student_id: str):
    rows = get_student_scores(student_id)
    return [_row_to_score_dict(r) for r in rows]


@app.get("/students/{student_id}/delta")
def student_delta(student_id: str):
    return compute_delta(student_id)


@app.get("/students/{student_id}/narrative")
def student_narrative(student_id: str):
    name = _get_student_name(student_id)
    return generate_narrative(student_id, name)


class SeedBody(BaseModel):
    remark: str


@app.post("/students/{student_id}/seed")
def post_seed(student_id: str, body: SeedBody):
    if not body.remark.strip():
        raise HTTPException(status_code=400, detail="Remark cannot be empty.")
    try:
        seed_student_from_text(student_id, body.remark)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    return {"ok": True}


# ══════════════════════════════════════════════════════════════
# SESSIONS
# ══════════════════════════════════════════════════════════════
@app.get("/sessions")
def get_all_sessions():
    client = get_supabase_client()
    res = (
        client.table("sessions")
        .select("*")
        .order("date", desc=True)
        .execute()
    )
    return res.data or []


@app.get("/sessions/{session_id}")
def get_session(session_id: str):
    client = get_supabase_client()
    res = (
        client.table("sessions")
        .select("*")
        .eq("session_id", session_id)
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Session not found.")
    return res.data[0]


class SessionCreate(BaseModel):
    session_type: str = "debate"
    notes: str = ""


@app.post("/sessions")
def post_session(body: SessionCreate):
    sid = create_session(body.session_type, body.notes)
    return {"session_id": sid}


class ScoreBody(BaseModel):
    student_id: str
    remark: str


@app.post("/sessions/{session_id}/score")
def post_score(session_id: str, body: ScoreBody):
    if not body.remark.strip():
        raise HTTPException(status_code=400, detail="Remark cannot be empty.")

    # Verify session exists first
    client = get_supabase_client()
    res = client.table("sessions").select("session_id").eq("session_id", session_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")

    try:
        scores = score_student_remark(body.student_id, session_id, body.remark)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    return scores


# ══════════════════════════════════════════════════════════════
# TRANSCRIBE (voice note → text)
# ══════════════════════════════════════════════════════════════
@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    allowed = {".wav", ".webm", ".mp3", ".m4a", ".ogg"}
    suffix  = Path(file.filename or "audio.webm").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported audio format '{suffix}'. Allowed: {allowed}"
        )

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Audio file is empty.")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(data)
            tmp_path = tmp.name

        from ssas.utils.whisper_transcriber import transcribe_audio
        text = transcribe_audio(tmp_path)
        return {"text": text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}") from e
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


# ══════════════════════════════════════════════════════════════
# ROSTER IMPORT
# ══════════════════════════════════════════════════════════════
@app.post("/roster/import")
async def roster_import(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in (".csv", ".pdf"):
        raise HTTPException(status_code=400, detail="Only .csv and .pdf are supported.")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="File is empty.")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(data)
            tmp_path = tmp.name

        if suffix == ".csv":
            import_from_csv(tmp_path)
        else:
            import_from_pdf(tmp_path)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    students = [
        {"id": s[0], "name": s[1], "email": s[2] or ""}
        for s in list_students()
    ]
    return {"students": students}


# ══════════════════════════════════════════════════════════════
# NL QUERY  (question → SQL → answer)
# ══════════════════════════════════════════════════════════════
class AskBody(BaseModel):
    question: str


@app.post("/ask")
def ask_question(body: AskBody):
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    result = nl_ask(body.question)
    if result.get("error"):
        raise HTTPException(status_code=502, detail=result["answer"])
    return result
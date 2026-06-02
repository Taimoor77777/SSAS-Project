# from ssas.database.db import get_supabase_client

# DIMENSIONS = [
#     "communication", "teamwork", "adaptability", "leadership",
#     "emotional_intelligence", "critical_thinking", "creative_thinking"
# ]

# def get_all_scores_for_student(student_id: str) -> list:
#     client = get_supabase_client()
#     response = client.table("scores").select(
#         "communication, teamwork, adaptability, leadership, emotional_intelligence, critical_thinking, creative_thinking, overall, sessions!inner(date, type)"
#     ).eq("student_id", student_id).execute()
    
#     rows = []
#     for r in response.data:
#         rows.append((
#             r["sessions"]["date"],
#             r["sessions"]["type"],
#             r["communication"],
#             r["teamwork"],
#             r["adaptability"],
#             r["leadership"],
#             r["emotional_intelligence"],
#             r["critical_thinking"],
#             r["creative_thinking"],
#             r["overall"]
#         ))
#     rows.sort(key=lambda x: x[0]) # order by date ASC
#     return rows

# def compute_delta(student_id: str) -> dict:
#     """
#     Computes improvement from first session to latest session per dimension.
#     """
#     rows = get_all_scores_for_student(student_id)
#     if len(rows) < 2:
#         return {}

#     first = rows[0]
#     latest = rows[-1]

#     # columns: date, type, comm, team, adapt, lead, ei, ct, creative, overall
#     dim_indices = {
#         "communication":          2,
#         "teamwork":               3,
#         "adaptability":           4,
#         "leadership":             5,
#         "emotional_intelligence": 6,
#         "critical_thinking":      7,
#         "creative_thinking":      8,
#         "overall":                9,
#     }

#     deltas = {}
#     for dim, idx in dim_indices.items():
#         first_val  = first[idx]
#         latest_val = latest[idx]
#         if first_val and first_val > 0:
#             delta_pct = round(((latest_val - first_val) / first_val) * 100, 1)
#         else:
#             delta_pct = 0
#         deltas[dim] = {
#             "first":   round(first_val, 2),
#             "latest":  round(latest_val, 2),
#             "delta":   round(latest_val - first_val, 2),
#             "delta_%": delta_pct
#         }
#     return deltas

# def get_cohort_summary() -> list:
#     """
#     Returns a list of all students with their latest overall score and delta.
#     """
#     client = get_supabase_client()
#     response = client.table("students").select("id, name").execute()
#     students = [(r["id"], r["name"]) for r in response.data]

#     summary = []
#     for student_id, name in students:
#         rows = get_all_scores_for_student(student_id)
#         if not rows:
#             continue
#         latest_overall = rows[-1][9]
#         first_overall  = rows[0][9]
#         delta = round(latest_overall - first_overall, 2)
#         summary.append({
#             "id":             student_id,
#             "name":           name,
#             "latest_overall": round(latest_overall, 2),
#             "improvement":    delta,
#             "sessions":       len(rows)
#         })

#     # Sort by improvement descending
#     summary.sort(key=lambda x: x["improvement"], reverse=True)
#     return summary

# def compute_trainer_impact_score() -> float:
#     """
#     Mean of all improvement deltas across all students.
#     Expressed on a 1-5 scale.
#     """
#     client = get_supabase_client()
#     response = client.table("students").select("id").execute()
#     students = [(r["id"],) for r in response.data]

#     all_deltas = []
#     for (student_id,) in students:
#         rows = get_all_scores_for_student(student_id)
#         if len(rows) >= 2:
#             first_overall  = rows[0][9]
#             latest_overall = rows[-1][9]
#             all_deltas.append(latest_overall - first_overall)

#     if not all_deltas:
#         return 0.0

#     return round(sum(all_deltas) / len(all_deltas), 2)

# def generate_narrative(student_id: str, name: str) -> list:
#     """
#     Returns pattern-detected text observations about a student.
#     """
#     rows = get_all_scores_for_student(student_id)
#     messages = []

#     if len(rows) < 2:
#         messages.append(f"Not enough sessions to detect patterns for {name}.")
#         return messages

#     deltas = compute_delta(student_id)
#     for dim, data in deltas.items():
#         if dim == "overall":
#             continue
#         d = data["delta"]
#         if d >= 0.5:
#             messages.append(f"📈 {dim.replace('_', ' ').title()}: improving (+{d} pts)")
#         elif d <= -0.5:
#             messages.append(f"⚠️ {dim.replace('_', ' ').title()}: declining ({d} pts) — needs attention")
#         else:
#             messages.append(f"➡️ {dim.replace('_', ' ').title()}: stable (change: {d} pts)")

#     return messages

# # Test
# if __name__ == "__main__":
#     from ssas.agents.roster_importer import list_students

#     print("\n=== COHORT SUMMARY ===")
#     summary = get_cohort_summary()
#     for s in summary:
#         print(f"{s['name']}: overall={s['latest_overall']}, improvement={s['improvement']}, sessions={s['sessions']}")

#     print(f"\n=== TRAINER IMPACT SCORE: {compute_trainer_impact_score()} / 5 ===")

#     if summary:
#         sid = summary[0]["id"]
#         name = summary[0]["name"]
#         print(f"\n=== NARRATIVE FOR {name.upper()} ===")
#         for line in generate_narrative(sid, name):
#             print(line)

import json
from ssas.database.db import get_supabase_client

DIMENSIONS = [
    "communication", "teamwork", "adaptability", "leadership",
    "emotional_intelligence", "critical_thinking", "creative_thinking"
]

# Maps qualitative baseline levels → numeric 1-5 scores
BASELINE_LEVEL_MAP = {
    "high":         4.0,
    "moderate":     3.0,
    "low":          2.0,
    "weak":         2.0,
    "not_observed": None,
}

def get_all_scores_for_student(student_id: str) -> list:
    client = get_supabase_client()
    response = client.table("scores").select(
        "communication, teamwork, adaptability, leadership, "
        "emotional_intelligence, critical_thinking, creative_thinking, "
        "overall, sessions!inner(date, type)"
    ).eq("student_id", student_id).execute()

    rows = []
    for r in response.data:
        rows.append((
            r["sessions"]["date"],
            r["sessions"]["type"],
            r["communication"],
            r["teamwork"],
            r["adaptability"],
            r["leadership"],
            r["emotional_intelligence"],
            r["critical_thinking"],
            r["creative_thinking"],
            r["overall"],
        ))
    rows.sort(key=lambda x: x[0])
    return rows

def get_baseline(student_id: str) -> dict | None:
    """
    Fetches the student's baseline JSON from Supabase and converts
    qualitative levels (high/moderate/low) into numeric 1-5 values.
    Returns None for any dimension marked not_observed.
    """
    client = get_supabase_client()
    response = client.table("students").select("baseline").eq("id", student_id).execute()

    if not response.data or not response.data[0].get("baseline"):
        return None

    raw = response.data[0]["baseline"]

    # Supabase returns jsonb as dict directly — no need to json.loads
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            return None

    numeric = {}
    for dim in DIMENSIONS:
        val = raw.get(dim, "not_observed")
        numeric[dim] = BASELINE_LEVEL_MAP.get(str(val).lower(), None)

    return numeric

def compute_delta(student_id: str) -> dict:
    """
    Computes improvement from baseline (or first session) → latest session.
    Baseline is the preferred starting point. Falls back to first session
    if no baseline exists for a given dimension.
    With only 1 session + baseline, still returns meaningful deltas.
    """
    rows = get_all_scores_for_student(student_id)
    baseline = get_baseline(student_id)

    if not rows:
        return {}

    latest = rows[-1]

    dim_indices = {
        "communication":          2,
        "teamwork":               3,
        "adaptability":           4,
        "leadership":             5,
        "emotional_intelligence": 6,
        "critical_thinking":      7,
        "creative_thinking":      8,
        "overall":                9,
    }

    deltas = {}
    for dim, idx in dim_indices.items():
        latest_val = latest[idx]

        # Determine starting point:
        # 1 — baseline numeric if available
        # 2 — first session score if 2+ sessions
        # 3 — None (show latest only, no delta)
        if dim == "overall":
            # For overall: average the baseline numeric values as proxy
            if baseline:
                vals = [v for v in baseline.values() if v is not None]
                first_val = round(sum(vals) / len(vals), 2) if vals else (rows[0][9] if len(rows) >= 2 else None)
            else:
                first_val = rows[0][9] if len(rows) >= 2 else None
        else:
            if baseline and baseline.get(dim) is not None:
                first_val = baseline[dim]
            elif len(rows) >= 2:
                first_val = rows[0][idx]
            else:
                first_val = None

        if first_val is None:
            deltas[dim] = {
                "first":   None,
                "latest":  round(float(latest_val), 2) if latest_val is not None else None,
                "delta":   None,
                "delta_%": None,
            }
            continue

        delta_val = round(float(latest_val) - float(first_val), 2)
        delta_pct = (
            round(((float(latest_val) - float(first_val)) / float(first_val)) * 100, 1)
            if float(first_val) > 0 else 0.0
        )

        deltas[dim] = {
            "first":   round(float(first_val), 2),
            "latest":  round(float(latest_val), 2),
            "delta":   delta_val,
            "delta_%": delta_pct,
        }

    return deltas

def get_cohort_summary() -> list:
    """
    Returns all students with their latest overall score and improvement delta.
    Uses baseline as the starting point where available.
    """
    client = get_supabase_client()
    response = client.table("students").select("id, name").execute()
    students = [(r["id"], r["name"]) for r in response.data]

    summary = []
    for student_id, name in students:
        rows = get_all_scores_for_student(student_id)
        if not rows:
            continue

        latest_overall = rows[-1][9]
        baseline = get_baseline(student_id)

        if baseline:
            vals = [v for v in baseline.values() if v is not None]
            first_overall = round(sum(vals) / len(vals), 2) if vals else (rows[0][9] if len(rows) >= 2 else latest_overall)
        elif len(rows) >= 2:
            first_overall = rows[0][9]
        else:
            first_overall = latest_overall

        delta = round(float(latest_overall) - float(first_overall), 2)
        summary.append({
            "id":             student_id,
            "name":           name,
            "latest_overall": round(float(latest_overall), 2),
            "improvement":    delta,
            "sessions":       len(rows),
        })

    summary.sort(key=lambda x: x["improvement"], reverse=True)
    return summary

def compute_trainer_impact_score() -> float:
    """
    Mean improvement delta across all students.
    Uses baseline as the starting point where available.
    """
    client = get_supabase_client()
    response = client.table("students").select("id").execute()
    students = [(r["id"],) for r in response.data]

    all_deltas = []
    for (student_id,) in students:
        rows = get_all_scores_for_student(student_id)
        if not rows:
            continue

        latest_overall = rows[-1][9]
        baseline = get_baseline(student_id)

        if baseline:
            vals = [v for v in baseline.values() if v is not None]
            first_overall = round(sum(vals) / len(vals), 2) if vals else None
        else:
            first_overall = rows[0][9] if len(rows) >= 2 else None

        if first_overall is not None:
            all_deltas.append(float(latest_overall) - float(first_overall))

    return round(sum(all_deltas) / len(all_deltas), 2) if all_deltas else 0.0

def generate_narrative(student_id: str, name: str) -> list:
    """
    Pattern-detected observations about a student.
    Works with just 1 session + baseline — no longer needs 2 sessions.
    """
    rows = get_all_scores_for_student(student_id)
    messages = []

    if not rows:
        messages.append(f"No session data recorded yet for {name}.")
        return messages

    deltas = compute_delta(student_id)
    if not deltas:
        messages.append("Not enough data to detect patterns yet.")
        return messages

    # Overall summary line — inserted at top
    overall = deltas.get("overall")
    if overall and overall["delta"] is not None:
        d = overall["delta"]
        if d > 0:
            messages.append(f"✅ Overall: improved by {d} pts since baseline")
        elif d < 0:
            messages.append(f"🔻 Overall: declined by {abs(d)} pts since baseline")
        else:
            messages.append("➡️ Overall: no change since baseline")

    # Per-dimension observations
    for dim in DIMENSIONS:
        data = deltas.get(dim)
        if not data:
            continue

        label = dim.replace("_", " ").title()

        if data["delta"] is None:
            # No baseline and only 1 session — just report the score
            if data["latest"] is not None:
                messages.append(
                    f"➡️ {label}: scored {data['latest']} / 5 "
                    f"(no prior baseline to compare)"
                )
            continue

        d   = data["delta"]
        pct = data["delta_%"]

        if d >= 1.0:
            messages.append(f"📈 {label}: strong improvement (+{d} pts, +{pct}%)")
        elif d >= 0.5:
            messages.append(f"📈 {label}: improving (+{d} pts, +{pct}%)")
        elif d <= -1.0:
            messages.append(f"⚠️ {label}: significant decline ({d} pts) — needs attention")
        elif d <= -0.5:
            messages.append(f"⚠️ {label}: slight decline ({d} pts)")
        else:
            messages.append(f"➡️ {label}: stable (change: {d} pts)")

    return messages


# ── Test ───────────────────────────────────────────────────────
if __name__ == "__main__":
    from ssas.agents.roster_importer import list_students

    print("\n=== COHORT SUMMARY ===")
    summary = get_cohort_summary()
    for s in summary:
        print(
            f"{s['name']}: overall={s['latest_overall']}, "
            f"improvement={s['improvement']}, sessions={s['sessions']}"
        )

    print(f"\n=== TRAINER IMPACT SCORE: {compute_trainer_impact_score()} / 5 ===")

    if summary:
        sid  = summary[0]["id"]
        name = summary[0]["name"]
        print(f"\n=== NARRATIVE FOR {name.upper()} ===")
        for line in generate_narrative(sid, name):
            print(line)

        print(f"\n=== DELTA FOR {name.upper()} ===")
        deltas = compute_delta(sid)
        for dim, data in deltas.items():
            print(f"  {dim}: {data}")
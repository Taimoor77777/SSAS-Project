import pandas as pd
import pdfplumber
import uuid
from ssas.database.db import get_supabase_client

def import_from_csv(file_path: str):
    """
    Expects columns: name, email (id is auto-generated)
    """
    df = pd.read_csv(file_path)
    df.columns = [c.strip().lower() for c in df.columns]

    if "name" not in df.columns:
        raise ValueError("CSV must have a 'name' column")

    client = get_supabase_client()
    added = 0
    skipped = 0

    for _, row in df.iterrows():
        student_id = str(uuid.uuid4())[:8]
        name  = str(row.get("name", "")).strip()
        email = str(row.get("email", "")).strip()

        if not name:
            continue

        try:
            client.table("students").insert({"id": student_id, "name": name, "email": email}).execute()
            added += 1
        except Exception:
            skipped += 1
    print(f"CSV import done — {added} added, {skipped} skipped.")

def import_from_pdf(file_path: str):
    """
    Extracts any table from a PDF that has a 'name' column.
    """
    client = get_supabase_client()
    added = 0

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                if not table or len(table) < 2:
                    continue

                headers = [str(h).strip().lower() for h in table[0]]
                if "name" not in headers:
                    continue

                name_idx = headers.index("name")
                email_idx = headers.index("email") if "email" in headers else None

                for row in table[1:]:
                    name = str(row[name_idx]).strip()
                    email = str(row[email_idx]).strip() if email_idx else ""

                    if not name or name.lower() == "none":
                        continue

                    student_id = str(uuid.uuid4())[:8]
                    try:
                        client.table("students").insert(
                            {"id": student_id, "name": name, "email": email}
                        ).execute()
                        added += 1
                    except Exception:
                        pass
    print(f"PDF import done — {added} students added.")

def list_students():
    client = get_supabase_client()
    response = client.table("students").select("id, name, email").execute()
    return [(r["id"], r["name"], r["email"]) for r in response.data]

# Test
if __name__ == "__main__":
    import_from_csv("data/students.csv")
    students = list_students()
    for s in students:
        print(s)
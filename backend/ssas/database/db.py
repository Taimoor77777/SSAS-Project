import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client, Client

# Load backend/.env when running from repo root or elsewhere
_backend_root = Path(__file__).resolve().parents[2]
load_dotenv(_backend_root / ".env")
load_dotenv(_backend_root.parent / ".env")


def get_supabase_client() -> Client:
    """
    Returns the Supabase client for server-side use.

    Prefer SUPABASE_SERVICE_ROLE_KEY on the backend so Row Level Security
    does not block inserts/updates. Never expose that key to the browser.
    """
    url: str = os.environ.get("SUPABASE_URL", "").strip()
    key: str = (
        os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        or os.environ.get("SUPABASE_KEY", "").strip()
    )
    if not url or not key:
        raise RuntimeError(
            "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY (or legacy SUPABASE_KEY) "
            "in the environment or backend/.env."
        )
    return create_client(url, key)

def init_db():
    """
    Supabase schemas should be applied via the Supabase dashboard's SQL Editor.
    """
    print("Notice: Database initialization is now managed via Supabase. Make sure tables are created there.")

if __name__ == "__main__":
    init_db()
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

_backend_root = Path(__file__).resolve().parents[2]
load_dotenv(_backend_root / ".env")
load_dotenv(_backend_root.parent / ".env")

DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"


def groq_chat_completion(user_prompt: str) -> str:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set in the environment or backend/.env.")

    model = (os.environ.get("GROQ_MODEL") or DEFAULT_GROQ_MODEL).strip()
    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": user_prompt}],
        temperature=0.2,
    )
    text = completion.choices[0].message.content
    if not text:
        raise RuntimeError("Groq returned an empty response.")
    return text.strip()


def parse_json_from_llm(text: str) -> dict:
    raw = text.strip()
    if raw.startswith("```"):
        segments = raw.split("```")
        raw = segments[1] if len(segments) >= 2 else raw
        if raw.lstrip().startswith("json"):
            raw = raw.lstrip()[4:].lstrip("\n")
    raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse LLM output as JSON: {e}\nRaw (truncated):\n{raw[:800]}")

from ssas.utils.groq_llm import groq_chat_completion, parse_json_from_llm

SIGNAL_PROMPT = """
You are a soft skills signal extractor. Read the trainer's remark about a student
and extract ONLY observable behavioral signals into JSON format.

IMPORTANT RULES:
- Do NOT assign any numerical scores
- Only extract what is explicitly mentioned or clearly implied
- Use null for anything not mentioned

Return ONLY valid JSON. No explanation, no preamble.

Remark: "{remark}"

Return JSON with these exact fields:
{{
  "communication_clarity": "high/moderate/low/null",
  "active_listening": true/false/null,
  "structured_delivery": true/false/null,
  "inclusive_behavior": true/false/null,
  "supported_peers": true/false/null,
  "dominated_discussion": true/false/null,
  "held_position_under_pressure": true/false/null,
  "shut_down_when_challenged": true/false/null,
  "incorporated_feedback": true/false/null,
  "took_initiative": true/false/null,
  "directed_group": true/false/null,
  "motivated_others": true/false/null,
  "passive_throughout": true/false/null,
  "emotional_stability": "stable/unstable/null",
  "empathy_observed": true/false/null,
  "argument_logic": "strong/moderate/weak/null",
  "used_evidence": true/false/null,
  "argument_conclusion": "strong/weak/null",
  "novel_idea_observed": true/false/null,
  "participation_count": integer or null,
  "confidence_trend": "improving/declining/stable/null"
}}
"""


def extract_signals(remark: str) -> dict:
    """
    Extract behavioral signals from a trainer's remark using Groq.
    Raises RuntimeError if the API call or JSON parsing fails.
    Raises ValueError if the remark is empty.
    """
    if not remark or not remark.strip():
        raise ValueError("Cannot extract signals from an empty remark.")

    prompt = SIGNAL_PROMPT.format(remark=remark)

    try:
        raw_text = groq_chat_completion(prompt)
    except Exception as e:
        raise RuntimeError(f"Groq API call failed: {e}") from e

    try:
        return parse_json_from_llm(raw_text)
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"Unexpected error parsing Groq response: {e}") from e

def score_communication(signals: dict) -> float:
    score = 3.0  # base
    if signals.get("communication_clarity") == "high":
        score += 0.5
    elif signals.get("communication_clarity") == "low":
        score -= 1.0
    if signals.get("active_listening") is True:
        score += 0.5
    if signals.get("structured_delivery") is True:
        score += 0.5
    return max(1.0, min(5.0, score))

def score_teamwork(signals: dict) -> float:
    score = 3.0
    if signals.get("inclusive_behavior") is True:
        score += 1.0
    if signals.get("supported_peers") is True:
        score += 0.5
    if signals.get("dominated_discussion") is True:
        score -= 1.5
    return max(1.0, min(5.0, score))

def score_adaptability(signals: dict) -> float:
    score = 3.0
    if signals.get("held_position_under_pressure") is True:
        score += 1.0
    if signals.get("shut_down_when_challenged") is True:
        score = min(score, 2.0)
    if signals.get("incorporated_feedback") is True:
        score += 0.5
    return max(1.0, min(5.0, score))

def score_leadership(signals: dict) -> float:
    score = 2.5
    if signals.get("took_initiative") is True:
        score += 1.0
    if signals.get("directed_group") is True:
        score += 0.5
    if signals.get("motivated_others") is True:
        score += 0.5
    if signals.get("passive_throughout") is True:
        score = min(score, 2.0)
    return max(1.0, min(5.0, score))

def score_emotional_intelligence(signals: dict) -> float:
    score = 3.0
    if signals.get("emotional_stability") == "stable":
        score += 0.5
    elif signals.get("emotional_stability") == "unstable":
        score -= 1.5
    if signals.get("empathy_observed") is True:
        score += 0.5
    return max(1.0, min(5.0, score))

def score_critical_thinking(signals: dict) -> float:
    score = 3.0
    if signals.get("argument_logic") == "strong":
        score += 1.0
    elif signals.get("argument_logic") == "weak":
        score -= 1.0
    if signals.get("used_evidence") is True:
        score += 0.5
    if signals.get("argument_conclusion") == "weak":
        score -= 0.5
    return max(1.0, min(5.0, score))

def score_creative_thinking(signals: dict) -> float:
    score = 2.5
    if signals.get("novel_idea_observed") is True:
        score += 1.5
    return max(1.0, min(5.0, score))

def compute_overall(scores: dict) -> float:
    weights = {
        "communication":          0.15,
        "teamwork":               0.15,
        "adaptability":           0.15,
        "leadership":             0.15,
        "emotional_intelligence": 0.15,
        "critical_thinking":      0.15,
        "creative_thinking":      0.10,
    }
    total = sum(scores[dim] * weights[dim] for dim in weights)
    return round(total, 2)

def score_all(signals: dict) -> dict:
    scores = {
        "communication":          score_communication(signals),
        "teamwork":               score_teamwork(signals),
        "adaptability":           score_adaptability(signals),
        "leadership":             score_leadership(signals),
        "emotional_intelligence": score_emotional_intelligence(signals),
        "critical_thinking":      score_critical_thinking(signals),
        "creative_thinking":      score_creative_thinking(signals),
    }
    scores["overall"] = compute_overall(scores)
    return scores

# Test
# if __name__ == "__main__":
#     sample_signals = {
#         "communication_clarity": "high",
#         "active_listening": True,
#         "structured_delivery": True,
#         "inclusive_behavior": True,
#         "supported_peers": True,
#         "held_position_under_pressure": True,
#         "argument_logic": "moderate",
#         "used_evidence": False,
#         "argument_conclusion": "weak",
#         "novel_idea_observed": False,
#         "passive_throughout": False,
#     }
#     result = score_all(sample_signals)
#     for dim, val in result.items():
#         print(f"{dim}: {val}")
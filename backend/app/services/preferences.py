# backend/app/services/preferences.py
from collections import defaultdict
from typing import Dict, Tuple

def learn_preferences(historical_rows):
    """
    historical_rows: list of dicts {"CrewID", "Origin", "Destination", "StartHour"}
    Returns scores dict: keys (crewID, (origin,dest,startHour)) -> float in [-1,1]
    """
    counts = defaultdict(lambda: defaultdict(int))
    for r in historical_rows:
        key = (r.get("Origin"), r.get("Destination"), int(r.get("StartHour", 0)))
        counts[r["CrewID"]][key] += 1

    scores: Dict[Tuple[int, tuple], float] = {}
    for crew, d in counts.items():
        vals = list(d.values())
        mean = sum(vals) / max(1, len(vals))
        denom = (sum((v - mean) ** 2 for v in vals) / max(1, len(vals))) ** 0.5 or 1.0
        for k, v in d.items():
            scores[(crew, k)] = max(-1.0, min(1.0, (v - mean) / (3 * denom)))
    return scores

def preference_score(scores, crew_id, origin, dest, start_hour):
    return scores.get((crew_id, (origin, dest, int(start_hour))), 0.0)

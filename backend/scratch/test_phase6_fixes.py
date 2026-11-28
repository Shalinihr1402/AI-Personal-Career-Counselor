import sys
import re
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

import matcher
matcher._load_engine()

# Check plural stemming
def stem_token(w: str) -> str:
    w = w.lower().strip()
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("es") and len(w) > 4 and not w.endswith("sses"):
        return w[:-2]
    if w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
        return w[:-1]
    return w

c_psych = next(c for c in matcher._CAREERS if "clinical and counseling" in c["title"].lower())
print("Career title:", c_psych["title"])

goal = "Psychologist Mental Health Counselor"
g_words = set(stem_token(w) for w in re.findall(r"\b[a-z]{3,}\b", goal.lower()))
t_words = set(stem_token(w) for w in re.findall(r"\b[a-z]{3,}\b", c_psych["title"].lower()))
overlap = g_words.intersection(t_words)
print("Stemmed overlap with psychologist:", overlap)

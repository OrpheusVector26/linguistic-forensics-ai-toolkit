"""Linguistic + cognitive-load markers. Hypothesis + confidence only.
Never a lie detector or diagnostic engine."""
import re
HEDGES={"maybe","perhaps","sort of","kind of","i guess","probably","around","somehow"}
FILLERS={"um","uh","like","you know","well"}
DISTANCING={"that person","they","them","it happened"}
def analyze(text):
    t=text.lower(); words=re.findall(r"[a-z']+",t); n=max(len(words),1)
    counts={"hedges":sum(t.count(h) for h in HEDGES),"fillers":sum(words.count(f) for f in FILLERS),
            "distancing":sum(t.count(d) for d in DISTANCING),
            "first_person":sum(words.count(p) for p in ("i","me","my")),
            "past_tense_proxy":sum(1 for w in words if w.endswith("ed"))}
    score=min(1.0,(counts["hedges"]+counts["fillers"]+counts["distancing"])/n*4)
    return {"counts":counts,"hypothesis":"elevated cognitive-load markers" if score>0.3 else "no elevation observed",
            "confidence":"low","score":round(score,3),
            "note":"Probabilistic markers only; not deception or diagnosis."}

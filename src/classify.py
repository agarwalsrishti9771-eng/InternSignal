"""InternSignal classifier: turns posting text into a Green, Grey or Red signal.

Try it on one sentence:
    python src/classify.py "CPT students are welcome to apply."
"""
import json
import re
import sys
from pathlib import Path

RULES = json.loads(
    (Path(__file__).parent.parent / "config" / "rules.json").read_text(encoding="utf-8")
)


def normalize(text):
    """Lowercase the text and iron out spelling differences the rules care about."""
    text = str(text or "").lower().replace("\u2019", "'")
    text = text.replace("can't", "cannot").replace("won't", "will not").replace("n't", " not")
    text = re.sub(r"\bu\.\s?s\.?(?=\W|$)", "us", text)
    text = re.sub(r"\bunited states\b", "us", text)
    return re.sub(r"\s+", " ", text).strip()


def _match_and_cut(text, rules):
    """Return the rules that match, plus the text with every match removed."""
    hits = []
    for rule in rules:
        for pattern in rule["patterns"]:
            found = re.search(pattern, text)
            if found:
                hits.append({"id": rule["id"], "label": rule["label"],
                             "evidence": found.group(0).strip()})
                text = re.sub(pattern, " ", text)
    return hits, text


def classify(text):
    """Return a dict with signal, reason, label and evidence for one posting."""
    text = normalize(text)
    for rule in RULES["neutral"]:
        text = re.sub(rule["pattern"], rule["replace"], text)

    red, text = _match_and_cut(text, RULES["red"])
    no_sponsor, text = _match_and_cut(text, RULES["grey_sponsorship"])
    green, text = _match_and_cut(text, RULES["green"])
    general, text = _match_and_cut(text, RULES["grey_general"])

    if red and green:
        return {"signal": "Grey", "reason": "conflicting",
                "label": RULES["fallback"]["conflicting"],
                "evidence": red[0]["evidence"] + " / " + green[0]["evidence"]}
    for signal, hits in (("Red", red), ("Green", green), ("Grey", no_sponsor), ("Grey", general)):
        if hits:
            top = hits[0]
            return {"signal": signal, "reason": top["id"],
                    "label": top["label"], "evidence": top["evidence"]}
    return {"signal": "Grey", "reason": "silent",
            "label": RULES["fallback"]["silent"], "evidence": ""}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Usage: python src/classify.py "paste the posting text here"')
    for key, value in classify(" ".join(sys.argv[1:])).items():
        print(f"{key:9} {value}")

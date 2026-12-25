import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from classify import classify  # noqa: E402

CASES = [
    ("CPT students are welcome to apply.", "Green"),
    ("We don't sponsor H-1B, but we accept CPT/OPT students.", "Green"),
    ("Visa sponsorship is available.", "Green"),
    ("We do not accept CPT or OPT.", "Red"),
    ("We can't hire F-1 students.", "Red"),
    ("US Citizens or Green Card holders only", "Red"),
    ("Must be able to obtain a security clearance.", "Red"),
    ("Must be authorized to work without sponsorship now or in the future.", "Grey"),
    ("Must be a U.S. citizen, permanent resident, or otherwise authorized to work.", "Grey"),
    ("We hire regardless of citizenship status.", "Grey"),
    ("You can opt out of emails at any time.", "Grey"),
    ("CPT students are welcome, but applicants must be U.S. citizens.", "Grey"),
    ("", "Grey"),
    ("US Person Required", "Red"),
    ("An active security clearance is required.", "Red"),
    ("We do not offer sponsorship (for example, H-1B or F-1/OPT).", "Red"),
]


@pytest.mark.parametrize("text,expected", CASES)
def test_signal(text, expected):
    assert classify(text)["signal"] == expected


def test_mixed_signals_are_flagged():
    text = "CPT students are welcome, but applicants must be U.S. citizens."
    assert classify(text)["reason"] == "conflicting"


@pytest.mark.xfail(reason="Known gap: 'sign CPT letters' is positive but no rule covers it yet")
def test_known_gap():
    assert classify("We are happy to sign CPT letters.")["signal"] == "Green"

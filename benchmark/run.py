import csv
import sys
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend" / "src"))

from ek_naam.engine import person_view, strict_form

CASHFREE = {
    "direct_match": "same_person",
    "good_partial_match": "same_person",
    "moderate_partial_match": "unclear",
    "poor_partial_match": "different_person",
    "no_match": "different_person",
}


def exact(a, b):
    return "same_person" if strict_form(a) == strict_form(b) else "different_person"


def fuzzy(a, b):
    score = SequenceMatcher(None, strict_form(a), strict_form(b)).ratio()
    if score >= 0.9:
        return "same_person"
    if score >= 0.75:
        return "unclear"
    return "different_person"


def engine(a, b):
    try:
        return person_view(a, b)[0].value
    except NotImplementedError:
        return None


def engine_reasons(a, b):
    try:
        return [reason.value for reason in person_view(a, b)[1]]
    except NotImplementedError:
        return []


def cashfree(row):
    return CASHFREE.get(row["cashfree_category"].strip().lower().replace(" ", "_"))


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    methods = {
        "exact": lambda r: exact(r["reference"], r["other"]),
        "fuzzy": lambda r: fuzzy(r["reference"], r["other"]),
        "cashfree": cashfree,
        "ek_naam": lambda r: engine(r["reference"], r["other"]),
    }
    scores = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    reason_score = [0, 0]
    for r in rows:
        for name, method in methods.items():
            got = method(r)
            if got is None:
                continue
            for bucket in (r["category"], "all"):
                scores[name][bucket][1] += 1
                scores[name][bucket][0] += got == r["expected_person"]
        expected_reason = r.get("expected_reason", "").strip()
        if expected_reason:
            reason_score[1] += 1
            reason_score[0] += engine_reasons(r["reference"], r["other"]) == [expected_reason]
    categories = sorted({r["category"] for r in rows}) + ["all"]
    print("| method | " + " | ".join(categories) + " |")
    print("|---" * (len(categories) + 1) + "|")
    for name in methods:
        cells = []
        for c in categories:
            right, total = scores[name][c]
            cells.append(f"{right}/{total}" if total else "-")
        print(f"| {name} | " + " | ".join(cells) + " |")
    if reason_score[1]:
        print(f"\nEk Naam expected-reason checks: {reason_score[0]}/{reason_score[1]}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).with_name("pairs.csv")))

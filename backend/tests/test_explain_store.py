from ek_naam import config
from ek_naam.explain import explain
from ek_naam.store import save_result


def comparison(**overrides):
    base = {
        "document": "marksheet",
        "field": "name",
        "reference": "Pooja Kumari",
        "value": "Puja Kumari",
        "portal": "will_likely_fail",
        "person": "same_person",
        "reasons": ["phonetic_variant"],
        "fix": {"change": "aadhaar", "source": "PM-USP CSSS FAQ Q15a", "binding": True},
    }
    base.update(overrides)
    return base


def test_english_same_person_with_binding_fix():
    text = explain([comparison()], "en")
    assert "Puja Kumari" in text and "Pooja Kumari" in text
    assert "official FAQ" in text and "Aadhaar" in text


def test_hindi_text_is_hindi():
    text = explain([comparison()], "hi")
    assert "मार्कशीट" in text and "आधिकारिक FAQ" in text


def test_match_has_no_fix_sentence():
    text = explain([comparison(portal="match", fix=None)], "en")
    assert "matches your Aadhaar exactly" in text


def test_unclear_asks_to_check_original():
    text = explain([comparison(person="unclear", fix=None)], "en")
    assert "check your original document" in text


def test_non_binding_fix_is_a_suggestion():
    fix = {"change": "passbook", "source": "", "binding": False}
    text = explain([comparison(document="passbook", fix=fix)], "en")
    assert text.count("Suggestion") == 1


def test_empty_comparisons():
    assert explain([], "en") == "No problems found."


class FakeTable:
    def __init__(self):
        self.items = []

    def put_item(self, Item):
        self.items.append(Item)


def test_store_keeps_verdicts_only_and_sets_expiry():
    result = {
        "scheme": "pm-usp-csss",
        "explanation": {"language": "en", "text": "contains Pooja Kumari"},
        "comparisons": [comparison()],
    }
    table = FakeTable()
    expires = save_result("abc", result, table)
    item = table.items[0]
    flat = str(item)
    assert "Pooja" not in flat and "Puja" not in flat
    assert item["comparisons"][0]["portal"] == "will_likely_fail"
    assert item["expiresAtEpoch"] > 0
    assert expires.endswith("Z")

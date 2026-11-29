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
    assert "Aadhaar" in text and "Puja Kumari" in text


def test_hindi_text_is_hindi():
    text = explain([comparison()], "hi")
    assert "मार्कशीट" in text and "आधार" in text


def test_match_has_no_fix_sentence():
    text = explain([comparison(portal="match", fix=None)], "en")
    assert "matches your Aadhaar exactly" in text


def test_unclear_asks_to_check_original():
    text = explain([comparison(person="unclear", fix=None)], "en")
    assert "check your original document" in text


def test_sentence_fix_is_translated_to_hindi():
    fix = {
        "change": "confirm the account-holder name with the bank before correcting a record",
        "source": "",
        "binding": False,
    }
    text = explain([comparison(document="passbook", fix=fix)], "hi")
    assert "बैंक" in text and "confirm the" not in text


def dob(**overrides):
    base = {
        "document": "marksheet", "field": "dob", "reference": "2006-05-08",
        "value": "2006-08-05", "portal": "will_likely_fail", "dob": "different",
        "reasons": ["dob_different", "day_month_swapped"], "fix": None,
    }
    base.update(overrides)
    return base


def test_dob_different_with_swap_is_explained():
    text = explain([dob()], "en")
    assert "05/08/2006" in text and "08/05/2006" in text and "swapped" in text


def test_dob_not_printed_adds_nothing():
    assert explain([dob(dob="not_printed", portal=None, reasons=[])], "en") == "No problems found."


def test_dob_year_only_line():
    assert "only the year" in explain([dob(dob="year_only", reasons=[])], "en")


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
        "comparisons": [comparison(), dob()],
    }
    table = FakeTable()
    expires = save_result("abc", result, table)
    item = table.items[0]
    flat = str(item)
    assert "Pooja" not in flat and "Puja" not in flat
    assert item["comparisons"][0]["portal"] == "will_likely_fail"
    assert item["expiresAtEpoch"] > 0
    assert expires.endswith("Z")


def test_unreadable_aadhaar_dob_names_the_aadhaar():
    from ek_naam.explain import explain

    comparisons = [
        {"document": "marksheet", "field": "dob", "dob": "unreadable", "reference": None, "value": "2006-07-22", "reasons": []},
        {"document": "passbook", "field": "dob", "dob": "unreadable", "reference": None, "value": "2006-07-22", "reasons": []},
    ]
    text = explain(comparisons, "en")
    assert text == "We could not read the date of birth on your Aadhaar. Please retake the photo."

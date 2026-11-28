from ek_naam.engine import Person, Reason, person_view


def test_same_name():
    person, reasons = person_view("Pooja Kumari", "Pooja Kumari")
    assert person is Person.SAME_PERSON
    assert reasons == []


def test_case_and_spacing_difference():
    person, reasons = person_view("Pooja Kumari", "POOJA  KUMARI")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.CASE_OR_SPACING]


def test_honorific():
    person, reasons = person_view("Mr. Arjav Jain", "Arjav Jain")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.HONORIFIC]


def test_word_order():
    person, reasons = person_view("Arjav Jain", "Jain Arjav")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.WORD_ORDER]


def test_initial_is_unclear():
    person, reasons = person_view("Pooja Kumari", "P. Kumari")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.INITIAL_ONLY]


def test_phonetic_variant():
    person, reasons = person_view("Pooja Kumari", "Puja Kumari")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.PHONETIC_VARIANT]


def test_missing_name_part_is_unclear():
    person, reasons = person_view("Pooja Kumari", "Pooja")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.MISSING_PART]


def test_different_names():
    person, reasons = person_view("Pooja Kumari", "Ravi Sharma")
    assert person is Person.DIFFERENT_PERSON
    assert reasons == [Reason.DIFFERENT_NAME]


def test_devanagari_and_latin():
    person, reasons = person_view("पूजा कुमारी", "Pooja Kumari")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.SCRIPT_DIFFERENCE]

def test_abbreviation_is_unclear():
    person, reasons = person_view(
        "Mahendra Pratap Singh",
        "Mahen Pratap Singh",
    )
    assert person is Person.UNCLEAR
    assert reasons == [Reason.ABBREVIATION]


def test_close_spelling_without_same_phonetic_key_needs_review():
    person, reasons = person_view("Pooja Kumari", "Pooja Kumri")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.PHONETIC_VARIANT]


def test_punctuation_cleanup_keeps_the_same_name():
    person, reasons = person_view("Pooja, Kumari", "Pooja Kumari")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.CASE_OR_SPACING]


def test_missing_name_is_unclear():
    person, reasons = person_view("Pooja Kumari", "")
    assert person is Person.UNCLEAR
    assert reasons == []

def test_single_character_suffix_extension_uses_current_different_name_rule():
    person, reasons = person_view("Ravi", "Ravik")
    assert person is Person.DIFFERENT_PERSON
    assert reasons == [Reason.DIFFERENT_NAME]

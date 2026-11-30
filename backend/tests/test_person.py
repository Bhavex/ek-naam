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

def test_attested_one_letter_name_difference_is_different_person():
    person, reasons = person_view("Meera Nair", "Meena Nair")
    assert person is Person.DIFFERENT_PERSON
    assert reasons == [Reason.DIFFERENT_NAME]

def test_unattested_one_letter_variant_stays_unclear():
    pairs = [
        ("Ravi", "Ravik"),
        ("Ravik", "Ravi"),
        ("Ravi Sharma", "Ravik Sharma"),
    ]
    for reference, other in pairs:
        person, reasons = person_view(reference, other)
        assert person is Person.UNCLEAR
        assert reasons == [Reason.NEAR_MATCH_CHECK_ORIGINAL]

def test_close_spelling_is_different_only_when_both_forms_are_attested():
    person, reasons = person_view("Pooja Kumari", "Pooja Kumri")
    assert person is Person.DIFFERENT_PERSON
    assert reasons == [Reason.DIFFERENT_NAME]

def test_attested_one_letter_suffix_difference_is_different_person():
    person, reasons = person_view("Pooja Kumari", "Pooja Kumar")
    assert person is Person.DIFFERENT_PERSON
    assert reasons == [Reason.DIFFERENT_NAME]

def test_punctuation_cleanup_keeps_the_same_name():
    person, reasons = person_view("Pooja, Kumari", "Pooja Kumari")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.CASE_OR_SPACING]

def test_missing_name_is_unclear():
    person, reasons = person_view("Pooja Kumari", "")
    assert person is Person.UNCLEAR
    assert reasons == []

def test_multiple_one_letter_parts_cannot_be_upgraded_by_phonetic_match():
    person, reasons = person_view("Ravi Sharma", "Revi Sherma")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.PHONETIC_VARIANT]

def test_multiple_letter_difference_in_one_part_is_different_person():
    for reference, other in (("Aman", "Amit"), ("Aman Gupta", "Amit Gupta")):
        person, reasons = person_view(reference, other)
        assert person is Person.DIFFERENT_PERSON
        assert reasons == [Reason.DIFFERENT_NAME]

def test_approved_abbreviations_remain_same_person():
    for reference, other in (
        ("Kr. Sharma", "Kumar Sharma"),
        ("Mohd Khan", "Mohammad Khan"),
    ):
        person, reasons = person_view(reference, other)
        assert person is Person.SAME_PERSON
        assert reasons == [Reason.ABBREVIATION]

def test_arjav_name_parts_are_order_independent_not_position_labeled():
    person, reasons = person_view("Talati Arjav Kumar", "Arjav Kumar Talati")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.WORD_ORDER]

    person, reasons = person_view("Arjav Kumar Talati", "Arjav Kumar Tiwari")
    assert person is Person.DIFFERENT_PERSON
    assert reasons == [Reason.DIFFERENT_NAME]

def test_distinct_name_parts_with_other_parts_matching_are_different():
    for reference, other in (
        ("Aman Kumar Talati", "Amit Kumar Talati"),
        ("Meera Nair", "Meena Nair"),
    ):
        person, reasons = person_view(reference, other)
        assert person is Person.DIFFERENT_PERSON
        assert reasons == [Reason.DIFFERENT_NAME]

def test_requested_hindi_latin_name_pair():
    person, reasons = person_view("मीरा नायर", "Meera Nair")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.SCRIPT_DIFFERENCE]

def test_leading_titles_are_removed_but_middle_parts_are_preserved():
    for reference in (
        "Kumari Meera Nair",
        "Sardar Meera Nair",
        "कुमारी मीरा नायर",
        "सरदार मीरा नायर",
    ):
        person, reasons = person_view(reference, "Meera Nair")
        assert person is Person.SAME_PERSON
        assert reasons == [Reason.HONORIFIC]

    person, reasons = person_view("Meera Kumari Nair", "Meera Nair")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.MISSING_PART]

def test_generic_dotted_abbreviation_expansions_with_context():
    for reference, other in (
        ("Md. Nair", "Mohammad Nair"),
        ("Ch. Nair", "Choudhary Nair"),
    ):
        person, reasons = person_view(reference, other)
        assert person is Person.SAME_PERSON
        assert reasons == [Reason.ABBREVIATION]

    person, reasons = person_view("Km. Nair", "Kumari Nair")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.HONORIFIC]


def test_general_name_romanization_variants():
    for reference, other in (
        ("Mohammed Arif", "Mohammad Aarif"),
        ("Lakshmi Narayanan", "Laxmi Narayanan"),
        ("Sachin Kushwaha", "Sachin Kushwah"),
    ):
        person, reasons = person_view(reference, other)
        assert person is Person.SAME_PERSON
        assert reasons == [Reason.PHONETIC_VARIANT]


def test_dotted_name_abbreviations_with_matching_context():
    for reference, other in (
        ("Md. Salim Ansari", "Mohammed Salim Ansari"),
        ("Ramesh Chandra Joshi", "Ramesh Ch. Joshi"),
    ):
        person, reasons = person_view(reference, other)
        assert person is Person.SAME_PERSON
        assert reasons == [Reason.ABBREVIATION]


def test_cross_script_vowel_variant_with_two_matching_name_parts():
    person, reasons = person_view("Rahul Kumar Verma", "राहुल कुमार वर्मा")
    assert person is Person.SAME_PERSON
    assert reasons == [Reason.SCRIPT_DIFFERENCE]


def test_ocr_like_letter_class_difference_stays_unclear():
    person, reasons = person_view("Sneha Reddy Gandla", "Sneha Reddy Gandia")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.NEAR_MATCH_CHECK_ORIGINAL]


def test_mixed_script_ocr_debris_stays_unclear():
    person, reasons = person_view("Ankit Sharma", "अंकित erat j")
    assert person is Person.UNCLEAR
    assert reasons == [Reason.NEAR_MATCH_CHECK_ORIGINAL]


def test_oversized_name_fails_closed_before_fuzzy_matching():
    oversized = "A" * 513
    person, reasons = person_view(oversized, oversized)
    assert person is Person.UNCLEAR
    assert reasons == []

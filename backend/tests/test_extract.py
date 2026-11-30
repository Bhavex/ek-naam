from ek_naam.extract import parse_date, pick_fields


def lines(*texts, conf=95.0):
    return [
        {"text": t, "conf": conf, "words": [(w, conf) for w in t.split()]} for t in texts
    ]


def test_parse_date_variants():
    assert parse_date("DOB: 14/03/2005") == "2005-03-14"
    assert parse_date("Date of Birth 08-05-2006") == "2006-05-08"
    assert parse_date("no date here") is None
    assert parse_date("31/13/2005") is None


def test_aadhaar_reads_english_name_above_dob():
    got = pick_fields(
        "aadhaar",
        lines("Government of India", "पूजा कुमारी", "Pooja Kumari", "DOB: 14/03/2005", "Female"),
    )
    assert got["name"] == {"value": "Pooja Kumari", "reading": "confident"}
    assert got["dob"] == {"value": "2005-03-14", "reading": "confident"}


def test_aadhaar_falls_back_to_hindi_name():
    got = pick_fields("aadhaar", lines("पूजा कुमारी", "जन्म तिथि / DOB: 14/03/2005"))
    assert got["name"]["value"] == "पूजा कुमारी"


def test_marksheet_name_after_colon_skips_father():
    got = pick_fields(
        "marksheet",
        lines("Name of the Candidate : Puja Kumari", "Father's Name : Ramesh Kumar", "Date of Birth : 14/03/2005"),
    )
    assert got["name"]["value"] == "Puja Kumari"
    assert got["dob"]["value"] == "2005-03-14"


def test_passbook_name_on_next_line():
    got = pick_fields("passbook", lines("Account Holder", "Mrs. Pooja Kumari", "Branch Panchkula"))
    assert got["name"]["value"] == "Mrs. Pooja Kumari"


def test_low_confidence_is_flagged_not_guessed():
    got = pick_fields("marksheet", lines("Name : Puja Kumari", conf=60.0))
    assert got["name"]["reading"] == "check"


def test_missing_name_returns_none():
    got = pick_fields("passbook", lines("Branch Panchkula"))
    assert got["name"]["value"] is None


def test_label_words_do_not_lower_value_confidence():
    line = {
        "text": "Name : PUJA KUMARI",
        "conf": 40.0,
        "words": [("Name", 40.0), (":", 40.0), ("PUJA", 96.0), ("KUMARI", 94.0)],
    }
    got = pick_fields("marksheet", [line])
    assert got["name"] == {"value": "PUJA KUMARI", "reading": "confident"}


def test_one_weak_word_flags_the_value():
    line = {
        "text": "Name : PUJA KUMARI",
        "conf": 50.0,
        "words": [("Name", 95.0), (":", 95.0), ("PUJA", 96.0), ("KUMARI", 50.0)],
    }
    got = pick_fields("marksheet", [line])
    assert got["name"]["reading"] == "check"


def test_garbage_name_is_dropped_not_guessed():
    got = pick_fields("marksheet", lines("Candidate's Name : A se fA y ae"))
    assert got["name"]["value"] is None


def test_honorific_is_kept():
    got = pick_fields("passbook", lines("Account Holder : Mr. Ankit Sharma"))
    assert got["name"]["value"] == "Mr. Ankit Sharma"


def test_garbled_label_still_finds_the_value():
    got = pick_fields("passbook", lines("= Holder : Mr. Ankit Sharma", "Branch : Sample Branch"))
    assert got["name"]["value"] == "Mr. Ankit Sharma"


def test_caps_name_found_without_label():
    got = pick_fields(
        "marksheet",
        lines("SAMPLE STATE BOARD OF SECONDARY EDUCATION", "MOHAMMAD IMRAN KHAN", "Subject Max Marks"),
    )
    assert got["name"]["value"] == "MOHAMMAD IMRAN KHAN"


def test_trailing_fragment_from_next_line_is_dropped():
    from ek_naam.extract import trim_noise

    assert trim_noise("PUJA KUMARI Se") == "PUJA KUMARI"
    assert trim_noise("Rahul Kumar Verma") == "Rahul Kumar Verma"
    assert trim_noise("Sneha Reddy G") == "Sneha Reddy G"


def test_year_of_birth_is_read_as_year_only():
    from ek_naam.extract import find_dob

    lines = [{"text": "Rahul Kumar Verma"}, {"text": "Year of Birth : 2005"}]
    assert find_dob(lines) == (1, "2005")


def test_short_last_name_is_kept_when_name_is_not_caps():
    from ek_naam.extract import trim_noise

    assert trim_noise("Anna Mei Ng") == "Anna Mei Ng"

from ek_naam.engine import (
    DobStatus,
    Person,
    Portal,
    Reason,
    combine_identity,
    compare_dob,
    person_view,
    parse_dob,
)
from ek_naam.handler import compare


def document(document_type, name="Pooja Kumari", dob=None, reading="confident", include_dob=True):
    fields = {"name": {"value": name, "reading": "confident"}}
    if include_dob:
        fields["dob"] = {"value": dob, "reading": reading}
    return {"type": document_type, "fields": fields}


def test_indian_day_month_order_and_canonical_output():
    result = compare_dob(
        document("aadhaar", dob="01/02/2006"),
        document("marksheet", dob="2006-02-01"),
    )

    assert result.status is DobStatus.MATCH
    assert result.reference == "2006-02-01"
    assert result.value == "2006-02-01"
    assert result.portal is Portal.MATCH
    assert result.reasons == (Reason.DOB_FORMAT,)


def test_day_month_swap_is_a_dob_difference():
    result = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", dob="08/05/2006"),
    )

    assert result.status is DobStatus.DIFFERENT
    assert result.reference == "2006-08-05"
    assert result.value == "2006-05-08"
    assert result.portal is Portal.WILL_LIKELY_FAIL
    assert result.reasons == (Reason.DAY_MONTH_SWAPPED,)


def test_other_valid_difference_gets_regular_reason():
    result = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", dob="06/08/2006"),
    )

    assert result.status is DobStatus.DIFFERENT
    assert result.reasons == (Reason.DOB_DIFFERENT,)


def test_passbook_dob_is_not_printed_and_not_checked():
    result = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("passbook", include_dob=False),
    )

    assert result.status is DobStatus.NOT_PRINTED
    assert result.value is None
    assert result.portal is None


def test_low_confidence_dob_is_unreadable_and_not_checked():
    result = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", dob="08/05/2006", reading="check"),
    )

    assert result.status is DobStatus.UNREADABLE
    assert result.value is None
    assert result.portal is None


def test_expected_but_absent_dob_is_missing():
    result = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", include_dob=False),
    )

    assert result.status is DobStatus.MISSING
    assert result.portal is None


def test_invalid_calendar_date_is_unreadable():
    result = compare_dob(
        document("aadhaar", dob="31/02/2006"),
        document("marksheet", dob="01/03/2006"),
    )

    assert result.status is DobStatus.UNREADABLE
    assert result.portal is None


def test_identity_uses_both_signals_and_keeps_swapped_dates_unclear():
    same_name, _ = person_view("Pooja Kumari", "Pooja Kumari")
    same_dob = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", dob="05/08/2006"),
    )
    different_dob = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", dob="06/08/2006"),
    )
    swapped_dob = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", dob="08/05/2006"),
    )

    assert combine_identity(same_name, same_dob) is Person.SAME_PERSON
    assert combine_identity(same_name, different_dob) is Person.UNCLEAR
    assert combine_identity(same_name, swapped_dob) is Person.UNCLEAR
    passbook_dob = compare_dob(
        document("aadhaar", dob="05/08/2006"),
        document("passbook", include_dob=False),
    )
    assert combine_identity(same_name, passbook_dob) is Person.SAME_PERSON


def test_handler_emits_name_and_dob_rows_and_document_identity():
    documents = [
        document("aadhaar", dob="05/08/2006"),
        document("marksheet", name="Puja Kumari", dob="08/05/2006"),
        document("passbook", include_dob=False),
    ]

    comparisons = compare("pm-usp-csss", documents)

    assert [(row["document"], row["field"]) for row in comparisons] == [
        ("marksheet", "name"),
        ("marksheet", "dob"),
        ("passbook", "name"),
        ("passbook", "dob"),
    ]
    assert comparisons[1]["dob"] == "different"
    assert comparisons[1]["portal"] == "will_likely_fail"
    assert comparisons[1]["reasons"] == ["day_month_swapped"]
    assert comparisons[3]["dob"] == "not_printed"
    assert comparisons[3]["portal"] is None
    assert comparisons[3]["fix"] is None
    assert documents[0]["identity"] == "same_person"
    assert documents[1]["identity"] == "unclear"
    assert documents[2]["identity"] == "same_person"

def test_parse_year_only_and_labeled_english_or_hindi_birth_year():
    assert parse_dob("2005") == {"value": "2005", "precision": "year"}
    assert parse_dob("Year of Birth: 2005") == {
        "value": "2005",
        "precision": "year",
    }
    assert parse_dob("जन्म वर्ष: २००५") == {
        "value": "2005",
        "precision": "year",
    }
    assert parse_dob("01/02/2006") == {
        "value": "2006-02-01",
        "precision": "day",
    }


def test_equal_year_only_dobs_are_partial_not_a_match():
    result = compare_dob(
        document("aadhaar", dob="Year of Birth: 2005"),
        document("marksheet", dob="2005"),
    )

    assert result.status is DobStatus.YEAR_ONLY
    assert result.reference == result.value == "2005"
    assert result.reference_precision == result.precision == "year"
    assert result.portal is None
    assert result.reasons == ()


def test_different_year_only_dobs_are_a_portal_mismatch():
    result = compare_dob(
        document("aadhaar", dob="2005"),
        document("marksheet", dob="जन्म वर्ष: २००६"),
    )

    assert result.status is DobStatus.DIFFERENT
    assert result.reference == "2005"
    assert result.value == "2006"
    assert result.reference_precision == result.precision == "year"
    assert result.portal is Portal.WILL_LIKELY_FAIL
    assert result.reasons == (Reason.DOB_DIFFERENT,)


def test_year_only_against_full_date_is_unconfirmed_even_if_years_differ():
    result = compare_dob(
        document("aadhaar", dob="2005"),
        document("marksheet", dob="01/02/2006"),
    )

    assert result.status is DobStatus.YEAR_ONLY
    assert result.reference == "2005"
    assert result.value == "2006-02-01"
    assert result.reference_precision == "year"
    assert result.precision == "day"
    assert result.portal is None
    assert result.reasons == ()


def test_year_only_against_full_date_is_unconfirmed_when_years_agree():
    result = compare_dob(
        document("aadhaar", dob="2005"),
        document("marksheet", dob="01/02/2005"),
    )

    assert result.status is DobStatus.YEAR_ONLY
    assert result.portal is None
    assert result.reasons == ()


def test_full_date_against_year_only_is_also_unconfirmed():
    result = compare_dob(
        document("aadhaar", dob="01/02/2005"),
        document("marksheet", dob="2005"),
    )

    assert result.status is DobStatus.YEAR_ONLY
    assert result.reference_precision == "day"
    assert result.precision == "year"
    assert result.portal is None


def test_year_only_identity_is_neutral_except_mismatch_cannot_confirm_same_person():
    same_year = compare_dob(
        document("aadhaar", dob="2005"),
        document("marksheet", dob="2005"),
    )
    different_years = compare_dob(
        document("aadhaar", dob="2005"),
        document("marksheet", dob="2006"),
    )
    same_name, _ = person_view("Pooja Kumari", "Pooja Kumari")
    unclear_name, _ = person_view("Pooja Kumari", "P. Kumari")
    different_name, _ = person_view("Pooja Kumari", "Ravi Sharma")

    assert combine_identity(same_name, same_year) is Person.SAME_PERSON
    assert combine_identity(unclear_name, same_year) is Person.UNCLEAR
    assert combine_identity(different_name, same_year) is Person.DIFFERENT_PERSON
    assert combine_identity(same_name, different_years) is Person.UNCLEAR
    assert combine_identity(unclear_name, different_years) is Person.UNCLEAR
    assert combine_identity(different_name, different_years) is Person.DIFFERENT_PERSON


def test_handler_emits_year_precision_and_normalized_dob_fields():
    documents = [
        document("aadhaar", dob="2005"),
        document("marksheet", dob="Year of Birth: 2005"),
    ]

    comparisons = compare("pm-usp-csss", documents)
    dob_row = comparisons[1]

    assert dob_row["dob"] == "year_only"
    assert dob_row["reference"] == dob_row["value"] == "2005"
    assert dob_row["reference_precision"] == dob_row["precision"] == "year"
    assert dob_row["portal"] is None
    assert dob_row["fix"] is None
    assert documents[0]["fields"]["dob"] == {
        "value": "2005",
        "reading": "confident",
        "precision": "year",
    }
    assert documents[1]["fields"]["dob"] == {
        "value": "2005",
        "reading": "confident",
        "precision": "year",
    }
    assert documents[1]["identity"] == "same_person"

def test_full_date_parser_accepts_separator_and_devanagari_digit_variants():
    expected = {"value": "2006-08-05", "precision": "day"}
    assert parse_dob("05/08/2006") == expected
    assert parse_dob("05-08-2006") == expected
    assert parse_dob("05.08.2006") == expected
    assert parse_dob("०५/०८/२००६") == expected


def test_year_only_parser_rejects_invalid_year():
    assert parse_dob("Year of Birth: 0000") is None


def test_near_name_with_matching_dob_stays_unclear_and_portal_fails():
    documents = [
        document("aadhaar", name="Ravi", dob="05/08/2006"),
        document("marksheet", name="Ravik", dob="05/08/2006"),
    ]

    comparisons = compare("pm-usp-csss", documents)
    name_row, dob_row = comparisons

    assert name_row["person"] == "unclear"
    assert name_row["portal"] == "will_likely_fail"
    assert name_row["reasons"] == ["near_match_check_original"]
    assert name_row["fix"]["change"] == "Check the spelling on your original document."
    assert dob_row["dob"] == "match"
    assert dob_row["portal"] == "match"
    assert documents[1]["identity"] == "unclear"

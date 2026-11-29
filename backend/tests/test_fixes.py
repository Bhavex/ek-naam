from ek_naam.engine import Fix, Person, Portal, Reason, Verdict, fix_direction


def verdict(portal, person, *reasons):
    return Verdict(portal, person, list(reasons))


def test_marksheet_name_mismatch_uses_official_aadhaar_direction():
    fix = fix_direction(
        "pm-usp-csss",
        "marksheet",
        "name",
        verdict(Portal.WILL_LIKELY_FAIL, Person.SAME_PERSON, Reason.PHONETIC_VARIANT),
    )

    assert fix == Fix("aadhaar", "PM-USP CSSS FAQ Q15a", True)


def test_passbook_name_suggestion_is_non_binding():
    fix = fix_direction(
        "pm-usp-csss",
        "passbook",
        "name",
        verdict(Portal.WILL_LIKELY_FAIL, Person.SAME_PERSON, Reason.CASE_OR_SPACING),
    )

    assert fix is not None
    assert fix.binding is False
    assert "bank" in fix.change


def test_no_fix_when_name_match_says_different_person():
    fix = fix_direction(
        "pm-usp-csss",
        "marksheet",
        "name",
        verdict(Portal.WILL_LIKELY_FAIL, Person.DIFFERENT_PERSON, Reason.DIFFERENT_NAME),
    )

    assert fix is None


def test_no_fix_when_portal_name_already_matches():
    fix = fix_direction(
        "pm-usp-csss",
        "marksheet",
        "name",
        verdict(Portal.MATCH, Person.SAME_PERSON),
    )

    assert fix is None


def test_valid_dob_mismatch_uses_official_otr_guidance():
    fix = fix_direction(
        "pm-usp-csss",
        "marksheet",
        "dob",
        verdict(Portal.WILL_LIKELY_FAIL, Person.SAME_PERSON, Reason.DOB_DIFFERENT),
    )

    assert fix is not None
    assert fix.binding is True
    assert "OTR" in fix.change
    assert fix.source == "PM-USP CSSS FAQ Q15e-f"


def test_day_month_swap_returns_non_binding_review_guidance():
    fix = fix_direction(
        "pm-usp-csss",
        "marksheet",
        "dob",
        verdict(Portal.WILL_LIKELY_FAIL, Person.SAME_PERSON, Reason.DAY_MONTH_SWAPPED),
    )

    assert fix is not None
    assert fix.binding is False
    assert "DD/MM" in fix.change


def test_near_name_match_recommends_checking_original_spelling():
    fix = fix_direction(
        "pm-usp-csss",
        "marksheet",
        "name",
        verdict(
            Portal.WILL_LIKELY_FAIL,
            Person.UNCLEAR,
            Reason.NEAR_MATCH_CHECK_ORIGINAL,
        ),
    )

    assert fix == Fix(
        "Check the spelling on your original document.",
        "General name review guidance",
        False,
    )

from dataclasses import dataclass

from .verdicts import Fix, Person, Portal, Reason, Verdict


@dataclass(frozen=True)
class _FixRule:
    change: str
    source: str
    binding: bool
    required_reason: Reason | None = None
    requires_same_person: bool = True


# Scheme policy is kept in a rule table to make supported directions explicit.
_FIX_RULES = {
    ("pm-usp-csss", "marksheet", "name"): (
        _FixRule(
            "Check the spelling on your original document.",
            "General name review guidance",
            False,
            required_reason=Reason.NEAR_MATCH_CHECK_ORIGINAL,
            requires_same_person=False,
        ),
        _FixRule("aadhaar", "PM-USP CSSS FAQ Q15a", True),
    ),
    ("pm-usp-csss", "passbook", "name"): (
        _FixRule(
            "Check the spelling on your original document.",
            "General name review guidance",
            False,
            required_reason=Reason.NEAR_MATCH_CHECK_ORIGINAL,
            requires_same_person=False,
        ),
        _FixRule(
            "confirm the account-holder name with the bank before correcting a record",
            "General recommendation; the PM-USP CSSS FAQ does not specify a passbook correction direction",
            False,
        ),
    ),
    ("pm-usp-csss", "marksheet", "dob"): (
        _FixRule(
            "verify the correct DOB against official records; if it needs correction, update OTR and complete e-KYC and face authentication",
            "PM-USP CSSS FAQ Q15e-f",
            True,
            required_reason=Reason.DOB_DIFFERENT,
        ),
        _FixRule(
            "verify the DD/MM order against the original document before correcting any DOB record",
            "General recommendation; the FAQ does not specify which DOB is correct",
            False,
            required_reason=Reason.DAY_MONTH_SWAPPED,
        ),
    ),
}


def _key(value: str) -> str:
    return value.strip().casefold() if isinstance(value, str) else ""


def fix_direction(scheme: str, document: str, field: str, verdict: Verdict) -> Fix | None:
    key = (_key(scheme), _key(document), _key(field))
    rules = _FIX_RULES.get(key, ())
    if verdict.portal != Portal.WILL_LIKELY_FAIL:
        return None

    reasons = set(verdict.reasons or ())
    for rule in rules:
        if rule.requires_same_person and verdict.person != Person.SAME_PERSON:
            continue
        if rule.required_reason is not None and rule.required_reason not in reasons:
            continue
        return Fix(change=rule.change, source=rule.source, binding=rule.binding)
    return None
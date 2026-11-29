from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
import re
import unicodedata

from .verdicts import Person, Portal, Reason


class DobStatus(str, Enum):
    MATCH = "match"
    DIFFERENT = "different"
    YEAR_ONLY = "year_only"
    NOT_PRINTED = "not_printed"
    UNREADABLE = "unreadable"
    MISSING = "missing"


@dataclass(frozen=True)
class DobComparison:
    status: DobStatus
    reference: str | None
    value: str | None
    portal: Portal | None
    reasons: tuple[Reason, ...] = ()
    reference_precision: str | None = None
    precision: str | None = None


def _ascii_digits(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).strip()
    output: list[str] = []
    for char in normalized:
        if char.isdecimal():
            try:
                output.append(str(unicodedata.digit(char)))
            except ValueError:
                return ""
        else:
            output.append(char)
    return "".join(output)


def _year_only(text: str) -> dict[str, str] | None:
    patterns = (
        r"year\s+of\s+birth\s*[:\-]?\s*(\d{4})",
        r"जन्म\s*वर्ष\s*[:\-]?\s*(\d{4})",
    )
    year_text = next(
        (
            match.group(1)
            for pattern in patterns
            if (match := re.fullmatch(pattern, text, re.IGNORECASE))
        ),
        None,
    )
    if year_text is None and re.fullmatch(r"\d{4}", text):
        year_text = text
    if year_text is None:
        return None

    year = int(year_text)
    try:
        date(year, 1, 1)
    except ValueError:
        return None
    return {"value": f"{year:04d}", "precision": "year"}


def parse_dob(value: object) -> dict[str, str] | None:
    """Parse Indian DOBs and return a normalized value with its precision."""
    if not isinstance(value, str):
        return None

    text = _ascii_digits(value)
    if not text:
        return None

    iso_match = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if iso_match:
        year, month, day = map(int, iso_match.groups())
    else:
        indian_match = re.fullmatch(r"(\d{1,2})([/.-])(\d{1,2})\2(\d{4})", text)
        if indian_match:
            day, month, year = (
                int(indian_match.group(1)),
                int(indian_match.group(3)),
                int(indian_match.group(4)),
            )
        else:
            return _year_only(text)

    try:
        parsed = date(year, month, day)
    except ValueError:
        return None
    return {"value": parsed.isoformat(), "precision": "day"}


def _read_dob(
    document: dict,
) -> tuple[DobStatus | None, dict[str, str] | None, str | None]:
    if document.get("type") == "passbook":
        return DobStatus.NOT_PRINTED, None, None

    fields = document.get("fields")
    field = fields.get("dob") if isinstance(fields, dict) else None
    if not isinstance(field, dict):
        return DobStatus.MISSING, None, None

    if field.get("reading") == "check":
        return DobStatus.UNREADABLE, None, None

    raw_value = field.get("value")
    if not isinstance(raw_value, str) or not raw_value.strip():
        return DobStatus.MISSING, None, None

    if field.get("reading") != "confident":
        return DobStatus.UNREADABLE, None, None

    parsed = parse_dob(raw_value)
    if parsed is None:
        return DobStatus.UNREADABLE, None, None

    return None, parsed, raw_value.strip()


def _comparison(
    status: DobStatus,
    reference: dict[str, str] | None,
    value: dict[str, str] | None,
    portal: Portal | None,
    reasons: tuple[Reason, ...] = (),
) -> DobComparison:
    return DobComparison(
        status=status,
        reference=reference["value"] if reference else None,
        value=value["value"] if value else None,
        portal=portal,
        reasons=reasons,
        reference_precision=reference["precision"] if reference else None,
        precision=value["precision"] if value else None,
    )


def compare_dob(reference_document: dict, other_document: dict) -> DobComparison:
    """Compare DOB values without treating partial-year data as a full-date match."""
    reference_status, reference, reference_raw = _read_dob(reference_document)
    value_status, value, value_raw = _read_dob(other_document)

    if value_status is DobStatus.NOT_PRINTED:
        return _comparison(DobStatus.NOT_PRINTED, reference, None, None)

    unavailable = {DobStatus.UNREADABLE, DobStatus.MISSING}
    if reference_status in unavailable or value_status in unavailable:
        status = (
            DobStatus.UNREADABLE
            if DobStatus.UNREADABLE in (reference_status, value_status)
            else DobStatus.MISSING
        )
        return _comparison(status, reference, value, None)

    if reference is None or value is None:
        return _comparison(DobStatus.UNREADABLE, reference, value, None)

    reference_precision = reference["precision"]
    value_precision = value["precision"]
    if reference_precision == "year" or value_precision == "year":
        if reference_precision == value_precision == "year" and reference["value"] != value["value"]:
            return _comparison(
                DobStatus.DIFFERENT,
                reference,
                value,
                Portal.WILL_LIKELY_FAIL,
                (Reason.DOB_DIFFERENT,),
            )
        return _comparison(DobStatus.YEAR_ONLY, reference, value, None)

    reference_date = date.fromisoformat(reference["value"])
    value_date = date.fromisoformat(value["value"])

    if reference_date == value_date:
        reasons = (Reason.DOB_FORMAT,) if reference_raw != value_raw else ()
        return _comparison(DobStatus.MATCH, reference, value, Portal.MATCH, reasons)

    swapped = (
        reference_date.year == value_date.year
        and reference_date.day == value_date.month
        and reference_date.month == value_date.day
    )
    reason = Reason.DAY_MONTH_SWAPPED if swapped else Reason.DOB_DIFFERENT
    return _comparison(
        DobStatus.DIFFERENT,
        reference,
        value,
        Portal.WILL_LIKELY_FAIL,
        (reason,),
    )


def combine_identity(name_person: Person, dob: DobComparison) -> Person:
    """Use full DOB as a corroborating signal; year-only evidence stays weak."""
    if dob.reference_precision == dob.precision == "year":
        if dob.status is DobStatus.DIFFERENT and name_person is Person.SAME_PERSON:
            return Person.UNCLEAR
        return name_person

    if dob.status not in (DobStatus.MATCH, DobStatus.DIFFERENT):
        return name_person

    if Reason.DAY_MONTH_SWAPPED in dob.reasons:
        return Person.UNCLEAR

    if name_person is Person.SAME_PERSON and dob.status is DobStatus.MATCH:
        return Person.SAME_PERSON
    if name_person is Person.DIFFERENT_PERSON and dob.status is DobStatus.DIFFERENT:
        return Person.DIFFERENT_PERSON
    return Person.UNCLEAR

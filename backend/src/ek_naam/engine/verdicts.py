from dataclasses import dataclass, field
from enum import Enum


class Portal(str, Enum):
    MATCH = "match"
    WILL_LIKELY_FAIL = "will_likely_fail"


class Person(str, Enum):
    SAME_PERSON = "same_person"
    UNCLEAR = "unclear"
    DIFFERENT_PERSON = "different_person"


class Reason(str, Enum):
    CASE_OR_SPACING = "case_or_spacing"
    HONORIFIC = "honorific"
    ABBREVIATION = "abbreviation"
    PHONETIC_VARIANT = "phonetic_variant"
    WORD_ORDER = "word_order"
    INITIAL_ONLY = "initial_only"
    MISSING_PART = "missing_part"
    SCRIPT_DIFFERENCE = "script_difference"
    DIFFERENT_NAME = "different_name"
    NEAR_MATCH_CHECK_ORIGINAL = "near_match_check_original"
    DOB_FORMAT = "dob_format"
    DOB_DIFFERENT = "dob_different"
    DAY_MONTH_SWAPPED = "day_month_swapped"


@dataclass
class Verdict:
    portal: Portal | None
    person: Person
    reasons: list[Reason] = field(default_factory=list)


@dataclass
class Fix:
    change: str
    source: str
    binding: bool
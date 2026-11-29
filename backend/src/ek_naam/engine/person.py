from __future__ import annotations

from difflib import SequenceMatcher
import re
import unicodedata

from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

from .verdicts import Person, Reason


_HONORIFICS = {"mr", "mrs", "ms", "miss", "dr", "shri", "sri", "smt"}
_VOWELS = frozenset("aeiou")


def _romanize(value: str) -> tuple[str, bool]:
    """Transliterate Devanagari when present; otherwise leave text as written."""
    if any("\u0900" <= char <= "\u097f" for char in value):
        return transliterate(value, sanscript.DEVANAGARI, sanscript.ITRANS), True
    return value, False


def _tokens(value: str) -> tuple[list[str], bool]:
    value = unicodedata.normalize("NFKC", value or "").casefold()
    value, used_transliteration = _romanize(value)
    value = value.casefold()
    value = re.sub(r"[^\w\s]", " ", value, flags=re.UNICODE)
    return [token for token in value.split() if token not in _HONORIFICS], used_transliteration


def _phonetic_key(token: str) -> str:
    """Build a generic consonant/vowel pattern, without name-specific aliases."""
    key: list[str] = []
    for char in token.casefold():
        if char in _VOWELS:
            if not key or key[-1] != "V":
                key.append("V")
        elif char.isalpha() or char.isdigit():
            key.append(char)
    return "".join(key)


def _token_sets_match(left: list[str], right: list[str]) -> bool:
    return sorted(left) == sorted(right)


def _initial_match(left: list[str], right: list[str]) -> bool:
    """Check whether each token can be paired with an equal word or its initial."""
    if len(left) != len(right):
        return False
    remaining = list(right)
    for token in sorted(left, key=len):
        match = next(
            (
                candidate
                for candidate in remaining
                if token == candidate
                or (len(token) == 1 and candidate.startswith(token))
                or (len(candidate) == 1 and token.startswith(candidate))
            ),
            None,
        )
        if match is None:
            return False
        remaining.remove(match)
    return True


def _abbreviation_match(left: list[str], right: list[str]) -> bool:
    """Detect substantially shortened tokens without name-specific aliases."""
    if len(left) != len(right):
        return False
    remaining = list(right)
    abbreviated = False
    for token in sorted(left, key=len):
        match = next(
            (
                candidate
                for candidate in remaining
                if token == candidate
                or (
                    len(token) < len(candidate)
                    and len(token) / len(candidate) <= 0.75
                    and candidate.startswith(token)
                )
                or (
                    len(candidate) < len(token)
                    and len(candidate) / len(token) <= 0.75
                    and token.startswith(candidate)
                )
            ),
            None,
        )
        if match is None:
            return False
        abbreviated = abbreviated or len(token) != len(match)
        remaining.remove(match)
    return abbreviated


def _single_suffix_difference(left: list[str], right: list[str]) -> bool:
    """Detect otherwise equal names with one unmatched token differing by one suffix char."""
    if len(left) != len(right):
        return False
    unmatched_right = list(right)
    unmatched_left = []
    for token in left:
        if token in unmatched_right:
            unmatched_right.remove(token)
        else:
            unmatched_left.append(token)
    if len(unmatched_left) != 1 or len(unmatched_right) != 1:
        return False
    shorter, longer = sorted((unmatched_left[0], unmatched_right[0]), key=len)
    return len(longer) - len(shorter) == 1 and longer.startswith(shorter)


def _similarity(left: list[str], right: list[str]) -> float:
    left_text = " ".join(left)
    right_text = " ".join(right)
    ordered = SequenceMatcher(None, left_text, right_text).ratio()
    unordered = SequenceMatcher(None, " ".join(sorted(left)), " ".join(sorted(right))).ratio()
    return max(ordered, unordered)


def person_view(reference: str, other: str) -> tuple[Person, list[Reason]]:
    """Compare extracted names and explain the strongest matching signal."""
    original_left = unicodedata.normalize("NFKC", reference or "").strip()
    original_right = unicodedata.normalize("NFKC", other or "").strip()
    if not original_left.casefold() or not original_right.casefold():
        return Person.UNCLEAR, []

    raw_left = re.sub(r"[^\w\s]", " ", original_left.casefold(), flags=re.UNICODE).split()
    raw_right = re.sub(r"[^\w\s]", " ", original_right.casefold(), flags=re.UNICODE).split()
    left, left_transliterated = _tokens(reference)
    right, right_transliterated = _tokens(other)
    if not left or not right:
        return Person.UNCLEAR, []

    left_without_titles = [token for token in raw_left if token not in _HONORIFICS]
    right_without_titles = [token for token in raw_right if token not in _HONORIFICS]
    if left_without_titles == right_without_titles and raw_left != raw_right:
        return Person.SAME_PERSON, [Reason.HONORIFIC]

    script_differs = left_transliterated != right_transliterated
    if script_differs:
        phonetic_left = sorted(_phonetic_key(token) for token in left)
        phonetic_right = sorted(_phonetic_key(token) for token in right)
        if _token_sets_match(left, right) or phonetic_left == phonetic_right:
            return Person.SAME_PERSON, [Reason.SCRIPT_DIFFERENCE]

    if left == right:
        if original_left != original_right:
            return Person.SAME_PERSON, [Reason.CASE_OR_SPACING]
        return Person.SAME_PERSON, []

    if _token_sets_match(left, right):
        return Person.SAME_PERSON, [Reason.WORD_ORDER]

    if _initial_match(left, right):
        return Person.UNCLEAR, [Reason.INITIAL_ONLY]

    if _abbreviation_match(left, right):
        return Person.UNCLEAR, [Reason.ABBREVIATION]

    shorter, longer = sorted((left, right), key=len)
    if len(shorter) < len(longer) and all(token in longer for token in shorter):
        return Person.UNCLEAR, [Reason.MISSING_PART]

    phonetic_left = sorted(_phonetic_key(token) for token in left)
    phonetic_right = sorted(_phonetic_key(token) for token in right)
    if phonetic_left == phonetic_right:
        return Person.SAME_PERSON, [Reason.PHONETIC_VARIANT]

    if _single_suffix_difference(left, right):
        return Person.DIFFERENT_PERSON, [Reason.DIFFERENT_NAME]

    score = _similarity(left, right)
    if score >= 0.72:
        return Person.UNCLEAR, [Reason.PHONETIC_VARIANT]
    return Person.DIFFERENT_PERSON, [Reason.DIFFERENT_NAME]








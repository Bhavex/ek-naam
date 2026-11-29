from __future__ import annotations

from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path
import re
import sqlite3
import threading
import unicodedata

from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

from .limits import MAX_NAME_INPUT_CHARS
from .verdicts import Person, Reason


_HONORIFICS = {
    "mr", "mrs", "ms", "miss", "dr", "shri", "sri", "smt",
    "kumari", "sardar", "saradara",
}
_KNOWN_TOKEN_EQUIVALENTS = {
    frozenset(("kr", "kumar")),
    frozenset(("mohd", "mohammad")),
}
_VOWELS = frozenset("aeiou")


def _romanize(value: str) -> tuple[str, bool]:
    """Transliterate Devanagari when present; otherwise leave text as written."""
    if any("\u0900" <= char <= "\u097f" for char in value):
        return transliterate(value, sanscript.DEVANAGARI, sanscript.ITRANS).replace("M", "ṃ"), True
    return value, False


def _contains_mixed_latin_devanagari(value: str) -> bool:
    has_devanagari = any("\u0900" <= char <= "\u097f" for char in value)
    has_latin = any(
        char.isalpha() and unicodedata.name(char, "").startswith("LATIN ")
        for char in value
    )
    return has_devanagari and has_latin


def _tokens(value: str) -> tuple[list[str], bool, tuple[str, ...]]:
    value = unicodedata.normalize("NFKC", value or "").casefold()
    value, used_transliteration = _romanize(value)
    value = value.casefold()
    value = re.sub(r"[^\w\s]", " ", value, flags=re.UNICODE)
    tokens = value.split()
    title_end = 0
    while title_end < len(tokens) - 1 and _is_title_token(tokens[title_end]):
        title_end += 1
    return tokens[title_end:], used_transliteration, tuple(tokens[:title_end])


def _cross_script_form(token: str) -> str:
    """Normalize common Indic-to-Roman vowel, nasal, and schwa differences."""
    value = unicodedata.normalize("NFKC", token or "").casefold()
    # ITRANS anusvara and common Roman spellings vary before aspirated h.
    value = value.replace("ṃh", "nh").replace("ngh", "nh").replace("mh", "nh")
    value = value.replace("ṃ", "n")
    # A common Latin spelling uses x where another uses the Indic ksh cluster.
    value = value.replace("ksh", "x")
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = re.sub(r"ao$", "av", value)
    value = re.sub(r"ee|ii", "i", value)
    value = re.sub(r"oo|uu", "u", value)
    value = re.sub(r"aa", "a", value)
    value = value.replace("ai", "aya")

    consonants = "bcdfghjklmnpqrstvwxyz"
    schwa_pattern = rf"(?<=[{consonants}])a(?=[{consonants}])"
    previous = None
    while value != previous:
        previous = value
        value = re.sub(schwa_pattern, "", value)
    if value.endswith("a"):
        value = value[:-1]
    return value


def _romanization_spelling_form(token: str) -> str:
    """Fold generic spelling-length and Indic transliteration variants."""
    value = unicodedata.normalize("NFKD", (token or "").casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.replace("ksh", "x")
    return re.sub(r"([aeiou])\1+", r"\1", value)


def _common_token_count(left: list[str], right: list[str]) -> int:
    remaining = list(right)
    common = 0
    for token in left:
        if token in remaining:
            remaining.remove(token)
            common += 1
    return common


def _same_script_spelling_match(left: list[str], right: list[str]) -> bool:
    """Accept one conservative spelling variant when another name part anchors it."""
    if len(left) != len(right) or len(left) < 2:
        return False
    left_forms = [_romanization_spelling_form(token) for token in left]
    right_forms = [_romanization_spelling_form(token) for token in right]
    if (
        _token_sets_match(left_forms, right_forms)
        and _common_token_count(left, right) == len(left) - 1
    ):
        return True

    # A terminal inherent-vowel spelling can vary on the final name part. Keep
    # this positional and require every preceding part to match exactly; this
    # avoids equating distinct given names such as a base form plus final "a".
    if left[:-1] != right[:-1]:
        return False
    left_last, right_last = left_forms[-1], right_forms[-1]
    return left_last != right_last and (
        left_last == right_last + "a" or right_last == left_last + "a"
    )


def _has_spelling_evidence_for_phonetic_match(left: list[str], right: list[str]) -> bool:
    """Recognize vowel length spelling as support for an otherwise phonetic match."""
    return any(
        left_token != right_token
        and _phonetic_key(left_token) == _phonetic_key(right_token)
        and _romanization_spelling_form(left_token) == _romanization_spelling_form(right_token)
        for left_token in left
        for right_token in right
    )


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


def _consonants(token: str) -> str:
    return "".join(char for char in token.casefold() if char.isalpha() and char not in _VOWELS)


def _is_subsequence(shorter: str, longer: str) -> bool:
    position = 0
    for char in longer:
        if position < len(shorter) and shorter[position] == char:
            position += 1
    return position == len(shorter)


def _token_abbreviation(shorter: str, longer: str) -> bool:
    if len(shorter) >= len(longer) or len(shorter) / len(longer) > 0.75:
        return False
    if longer.startswith(shorter):
        return True

    short_consonants = _consonants(shorter)
    long_consonants = _consonants(longer)
    return len(short_consonants) >= 2 and _is_subsequence(short_consonants, long_consonants)


def _abbreviation_match(left: list[str], right: list[str]) -> bool:
    """Detect shortened tokens by prefix or consonant-sequence evidence."""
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
                or _token_abbreviation(token, candidate)
                or _token_abbreviation(candidate, token)
            ),
            None,
        )
        if match is None:
            return False
        abbreviated = abbreviated or len(token) != len(match)
        remaining.remove(match)
    return abbreviated


def _dotted_tokens(value: str) -> set[str]:
    """Return multi-character tokens explicitly marked as abbreviations."""
    result = set()
    for match in re.finditer(r"(?<!\w)([\w]+)\s*\.", value, flags=re.UNICODE):
        token, _ = _romanize(unicodedata.normalize("NFKC", match.group(1)).casefold())
        token = re.sub(r"[^\w]", "", token, flags=re.UNICODE).casefold()
        if len(token) > 1:
            result.add(token)
    return result


def _explicit_abbreviation_match(
    abbreviated: list[str], full: list[str], marked: set[str]
) -> bool:
    """Expand a dotted short form only when the other name parts pair uniquely."""
    if len(abbreviated) != len(full):
        return False
    remaining = list(full)
    expanded = False
    for token in sorted(abbreviated, key=len):
        if token in remaining:
            remaining.remove(token)
            continue
        if token not in marked or len(_consonants(token)) < 2:
            return False
        candidates = [
            candidate for candidate in remaining if _token_abbreviation(token, candidate)
        ]
        if len(candidates) != 1:
            return False
        remaining.remove(candidates[0])
        expanded = True
    return expanded and not remaining


def _dotted_abbreviation_match(
    left: list[str], right: list[str], dotted_left: set[str], dotted_right: set[str]
) -> bool:
    return _explicit_abbreviation_match(left, right, dotted_left) or _explicit_abbreviation_match(
        right, left, dotted_right
    )


def _is_title_token(token: str) -> bool:
    """Recognize honorifics and leading consonant initials of a title."""
    if token in _HONORIFICS:
        return True
    initials = _consonants(token)
    return len(token) == 2 and len(initials) >= 2 and any(
        _consonants(title).startswith(initials) for title in _HONORIFICS
    )


def _single_unmatched_pair(left: list[str], right: list[str]) -> tuple[str, str] | None:
    """Return the sole differing name part when all other parts match."""
    unmatched_right = list(right)
    unmatched_left = []
    for token in left:
        if token in unmatched_right:
            unmatched_right.remove(token)
        else:
            unmatched_left.append(token)
    if len(unmatched_left) != 1 or len(unmatched_right) != 1:
        return None
    return unmatched_left[0], unmatched_right[0]


_NAME_LEXICON_LOCK = threading.Lock()


@lru_cache(maxsize=1)
def _name_lexicon_connection() -> sqlite3.Connection | None:
    """Open the bundled read-only dictionary once without loading it into RAM."""
    database = Path(__file__).with_name("data") / "name_tokens.sqlite3"
    if not database.is_file():
        return None
    try:
        return sqlite3.connect(
            f"{database.as_uri()}?mode=ro&immutable=1",
            uri=True,
            check_same_thread=False,
        )
    except sqlite3.Error:
        return None


def _is_attested_name(token: str) -> bool:
    """Return lexical presence only; this does not infer gender or name-part role."""
    canonical = _cross_script_form(token)
    if len(canonical) < 2 or not canonical.isascii() or not canonical.isalpha():
        return False
    connection = _name_lexicon_connection()
    if connection is None:
        return False
    try:
        with _NAME_LEXICON_LOCK:
            return connection.execute(
                "SELECT 1 FROM name_tokens WHERE token = ?", (canonical,)
            ).fetchone() is not None
    except sqlite3.Error:
        return False


def _one_letter_edit(left: str, right: str) -> bool:
    """Detect one added, dropped, substituted, or adjacent-swapped letter."""
    if left == right or abs(len(left) - len(right)) > 1:
        return False

    if len(left) == len(right):
        first_difference = second_difference = None
        for index, (left_char, right_char) in enumerate(zip(left, right)):
            if left_char == right_char:
                continue
            if first_difference is None:
                first_difference = index
            elif second_difference is None:
                second_difference = index
            else:
                return False
        if first_difference is None:
            return False
        if second_difference is None:
            return True
        return (
            second_difference == first_difference + 1
            and left[first_difference] == right[second_difference]
            and left[second_difference] == right[first_difference]
        )

    shorter, longer = sorted((left, right), key=len)
    short_index = long_index = 0
    skipped = False
    while short_index < len(shorter):
        if shorter[short_index] == longer[long_index]:
            short_index += 1
            long_index += 1
        elif skipped:
            return False
        else:
            skipped = True
            long_index += 1
    return True


def _character_class(char: str) -> str:
    if char.isdigit():
        return "digit"
    if char.isalpha():
        return "vowel" if char.casefold() in _VOWELS else "consonant"
    return "other"


def _possible_ocr_edit(left: str, right: str) -> bool:
    """Keep a one-character class-confusion uncertain, never identical."""
    left_folded, right_folded = left.casefold(), right.casefold()
    # Lowercase OCR can merge the two narrow glyphs in "rn" into one "m".
    if left_folded != right_folded and left_folded.replace("rn", "m") == right_folded.replace(
        "rn", "m"
    ):
        return True

    if left_folded == right_folded or len(left_folded) != len(right_folded):
        return False

    differences = [
        (left_char, right_char)
        for left_char, right_char in zip(left_folded, right_folded)
        if left_char != right_char
    ]
    return len(differences) == 1 and _character_class(differences[0][0]) != _character_class(
        differences[0][1]
    )


def _has_one_letter_phonetic_pair(left: list[str], right: list[str]) -> bool:
    """Find a one-letter token edit that phonetic matching could otherwise hide."""
    return any(
        left_token != right_token
        and _phonetic_key(left_token) == _phonetic_key(right_token)
        and _one_letter_edit(left_token, right_token)
        for left_token in left
        for right_token in right
    )


def _similarity(left: list[str], right: list[str]) -> float:
    left_text = " ".join(left)
    right_text = " ".join(right)
    ordered = SequenceMatcher(None, left_text, right_text).ratio()
    unordered = SequenceMatcher(None, " ".join(sorted(left)), " ".join(sorted(right))).ratio()
    return max(ordered, unordered)


def person_view(reference: str, other: str) -> tuple[Person, list[Reason]]:
    """Compare bounded extracted names and explain the strongest matching signal."""
    if reference is None:
        reference = ""
    if other is None:
        other = ""
    if not isinstance(reference, str) or not isinstance(other, str):
        return Person.UNCLEAR, []
    if len(reference) > MAX_NAME_INPUT_CHARS or len(other) > MAX_NAME_INPUT_CHARS:
        return Person.UNCLEAR, []

    original_left = unicodedata.normalize("NFKC", reference).strip()
    original_right = unicodedata.normalize("NFKC", other).strip()
    if not original_left.casefold() or not original_right.casefold():
        return Person.UNCLEAR, []
    if _contains_mixed_latin_devanagari(reference) or _contains_mixed_latin_devanagari(other):
        return Person.UNCLEAR, [Reason.NEAR_MATCH_CHECK_ORIGINAL]

    left, left_transliterated, left_titles = _tokens(reference)
    right, right_transliterated, right_titles = _tokens(other)
    if not left or not right:
        return Person.UNCLEAR, []

    titles_differ = bool(left_titles or right_titles) and left_titles != right_titles
    if titles_differ and _token_sets_match(left, right):
        return Person.SAME_PERSON, [Reason.HONORIFIC]

    script_differs = left_transliterated != right_transliterated
    if not script_differs and _same_script_spelling_match(left, right):
        return Person.SAME_PERSON, [Reason.PHONETIC_VARIANT]

    unmatched_pair = _single_unmatched_pair(left, right)
    if unmatched_pair and frozenset(unmatched_pair) in _KNOWN_TOKEN_EQUIVALENTS:
        return Person.SAME_PERSON, [Reason.ABBREVIATION]

    if script_differs:
        cross_left = [_cross_script_form(token) for token in left]
        cross_right = [_cross_script_form(token) for token in right]
        if all(cross_left) and all(cross_right):
            if _token_sets_match(cross_left, cross_right):
                reason = Reason.HONORIFIC if titles_differ else Reason.SCRIPT_DIFFERENCE
                return Person.SAME_PERSON, [reason]
            cross_unmatched_pair = _single_unmatched_pair(cross_left, cross_right)
            if cross_unmatched_pair:
                if _consonants(cross_unmatched_pair[0]) == _consonants(cross_unmatched_pair[1]):
                    if _common_token_count(cross_left, cross_right) >= 2:
                        return Person.SAME_PERSON, [Reason.SCRIPT_DIFFERENCE]
                    return Person.UNCLEAR, [Reason.PHONETIC_VARIANT]
                if _possible_ocr_edit(*cross_unmatched_pair):
                    return Person.UNCLEAR, [Reason.NEAR_MATCH_CHECK_ORIGINAL]
                if _one_letter_edit(*cross_unmatched_pair):
                    if all(_is_attested_name(token) for token in cross_unmatched_pair):
                        return Person.DIFFERENT_PERSON, [Reason.DIFFERENT_NAME]
                    return Person.UNCLEAR, [Reason.NEAR_MATCH_CHECK_ORIGINAL]

    if unmatched_pair and _possible_ocr_edit(*unmatched_pair):
        return Person.UNCLEAR, [Reason.NEAR_MATCH_CHECK_ORIGINAL]
    if unmatched_pair and _one_letter_edit(*unmatched_pair):
        if all(_is_attested_name(token) for token in unmatched_pair):
            return Person.DIFFERENT_PERSON, [Reason.DIFFERENT_NAME]
        return Person.UNCLEAR, [Reason.NEAR_MATCH_CHECK_ORIGINAL]

    if script_differs:
        phonetic_left = sorted(_phonetic_key(token) for token in left)
        phonetic_right = sorted(_phonetic_key(token) for token in right)
        if _token_sets_match(left, right):
            return Person.SAME_PERSON, [Reason.SCRIPT_DIFFERENCE]
        if phonetic_left == phonetic_right:
            if _has_one_letter_phonetic_pair(left, right):
                if _has_spelling_evidence_for_phonetic_match(left, right):
                    return Person.SAME_PERSON, [Reason.PHONETIC_VARIANT]
                return Person.UNCLEAR, [Reason.PHONETIC_VARIANT]
            return Person.SAME_PERSON, [Reason.SCRIPT_DIFFERENCE]

    if left == right:
        if original_left != original_right:
            return Person.SAME_PERSON, [Reason.CASE_OR_SPACING]
        return Person.SAME_PERSON, []

    if _token_sets_match(left, right):
        return Person.SAME_PERSON, [Reason.WORD_ORDER]

    if _initial_match(left, right):
        return Person.UNCLEAR, [Reason.INITIAL_ONLY]

    if _dotted_abbreviation_match(left, right, _dotted_tokens(reference), _dotted_tokens(other)):
        return Person.SAME_PERSON, [Reason.ABBREVIATION]

    if _abbreviation_match(left, right):
        return Person.UNCLEAR, [Reason.ABBREVIATION]

    shorter, longer = sorted((left, right), key=len)
    if len(shorter) < len(longer) and all(token in longer for token in shorter):
        return Person.UNCLEAR, [Reason.MISSING_PART]

    phonetic_left = sorted(_phonetic_key(token) for token in left)
    phonetic_right = sorted(_phonetic_key(token) for token in right)
    if phonetic_left == phonetic_right:
        if _has_one_letter_phonetic_pair(left, right):
            if _has_spelling_evidence_for_phonetic_match(left, right):
                return Person.SAME_PERSON, [Reason.PHONETIC_VARIANT]
            return Person.UNCLEAR, [Reason.PHONETIC_VARIANT]
        return Person.SAME_PERSON, [Reason.PHONETIC_VARIANT]

    if unmatched_pair is not None:
        if _possible_ocr_edit(*unmatched_pair):
            return Person.UNCLEAR, [Reason.NEAR_MATCH_CHECK_ORIGINAL]
        return Person.DIFFERENT_PERSON, [Reason.DIFFERENT_NAME]

    score = _similarity(left, right)
    if score >= 0.72:
        return Person.UNCLEAR, [Reason.PHONETIC_VARIANT]
    return Person.DIFFERENT_PERSON, [Reason.DIFFERENT_NAME]

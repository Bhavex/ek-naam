import re
import unicodedata

from .limits import MAX_NAME_INPUT_CHARS
from .verdicts import Portal


def strict_form(name: str | None) -> str:
    if not isinstance(name, str) or len(name) > MAX_NAME_INPUT_CHARS:
        return ""
    text = unicodedata.normalize("NFC", name)
    text = re.sub(r"\s+", " ", text).strip()
    return text.casefold()


def portal_view(reference: str | None, other: str | None) -> Portal:
    left = strict_form(reference)
    right = strict_form(other)
    if left and right and left == right:
        return Portal.MATCH
    return Portal.WILL_LIKELY_FAIL

import re
import unicodedata

from .verdicts import Portal


def strict_form(name: str | None) -> str:
    text = unicodedata.normalize("NFC", name or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text.casefold()


def portal_view(reference: str | None, other: str | None) -> Portal:
    left = strict_form(reference)
    right = strict_form(other)
    if left and right and left == right:
        return Portal.MATCH
    return Portal.WILL_LIKELY_FAIL
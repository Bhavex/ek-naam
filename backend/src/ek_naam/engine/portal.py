import re
import unicodedata

from .verdicts import Portal


def strict_form(name: str) -> str:
    text = unicodedata.normalize("NFC", name)
    text = re.sub(r"\s+", " ", text).strip()
    return text.casefold()


def portal_view(reference: str, other: str) -> Portal:
    if strict_form(reference) == strict_form(other):
        return Portal.MATCH
    return Portal.WILL_LIKELY_FAIL

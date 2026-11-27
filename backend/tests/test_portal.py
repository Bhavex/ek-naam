import pytest

from ek_naam.engine import Portal, portal_view


@pytest.mark.parametrize(
    "reference, other",
    [
        ("Pooja Kumari", "Pooja Kumari"),
        ("Pooja Kumari", "POOJA KUMARI"),
        ("Pooja Kumari", "  Pooja   Kumari "),
        ("पूजा कुमारी", "पूजा कुमारी"),
    ],
)
def test_match(reference, other):
    assert portal_view(reference, other) is Portal.MATCH


@pytest.mark.parametrize(
    "reference, other",
    [
        ("Pooja Kumari", "Puja Kumari"),
        ("Pooja Kumari", "P. Kumari"),
        ("Pooja Kumari", "Kumari Pooja"),
        ("Pooja Kumari", "Pooja Kumari."),
        ("Mohammad Imran", "Md. Imran"),
    ],
)
def test_will_likely_fail(reference, other):
    assert portal_view(reference, other) is Portal.WILL_LIKELY_FAIL

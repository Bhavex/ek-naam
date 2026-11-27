from .verdicts import Person, Reason


def person_view(reference: str, other: str) -> tuple[Person, list[Reason]]:
    raise NotImplementedError

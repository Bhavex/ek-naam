def read_lines_with_textract(image: bytes) -> list[dict]:
    raise NotImplementedError


def pick_fields(document_type: str, lines: list[dict]) -> dict:
    raise NotImplementedError


def extract_fields(document_type: str, image: bytes) -> dict:
    raise NotImplementedError

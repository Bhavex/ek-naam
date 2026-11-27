def read_with_bedrock(document_type: str, image: bytes) -> dict:
    raise NotImplementedError


def read_lines_with_textract(image: bytes) -> list[str]:
    raise NotImplementedError


def extract_fields(document_type: str, image: bytes) -> dict:
    raise NotImplementedError

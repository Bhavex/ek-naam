import os

REGION = os.environ.get("AWS_REGION", "ap-southeast-2")
READING_CONFIDENCE_MIN = float(os.environ.get("READING_CONFIDENCE_MIN", "90"))
RESULTS_TABLE = os.environ.get("RESULTS_TABLE", "")
RESULT_TTL_SECONDS = int(os.environ.get("RESULT_TTL_SECONDS", "3600"))
MAX_REQUEST_BYTES = 5 * 1024 * 1024
DOCUMENT_TYPES = ("aadhaar", "marksheet", "passbook")
SCHEMES = ("pm-usp-csss",)
LANGUAGES = ("hi", "en")
OCR_BUDGET_SECONDS = float(os.environ.get("OCR_BUDGET_SECONDS", "12"))
OCR_HARD_SECONDS = float(os.environ.get("OCR_HARD_SECONDS", "20"))

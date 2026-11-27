import os

REGION = os.environ.get("AWS_REGION", "ap-southeast-2")
VISION_MODEL_ID = os.environ.get("VISION_MODEL_ID", "")
TEXT_MODEL_ID = os.environ.get("TEXT_MODEL_ID", "")
RESULTS_TABLE = os.environ.get("RESULTS_TABLE", "")
RESULT_TTL_SECONDS = int(os.environ.get("RESULT_TTL_SECONDS", "3600"))
MAX_REQUEST_BYTES = 5 * 1024 * 1024
DOCUMENT_TYPES = ("aadhaar", "marksheet", "passbook")
SCHEMES = ("pm-usp-csss",)
LANGUAGES = ("hi", "en")

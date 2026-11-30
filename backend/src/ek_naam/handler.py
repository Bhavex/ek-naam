import base64
import json
import logging
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from . import config
from .engine import (
    DobStatus,
    Person,
    Reason,
    Verdict,
    combine_identity,
    compare_dob,
    fix_direction,
    person_view,
    portal_view,
)
from .explain import explain, fix_sentence
from .extract import ImageUnreadable, extract_fields
from .store import save_result

log = logging.getLogger()
log.setLevel(logging.INFO)


class BadRequest(Exception):
    def __init__(self, code: str, message: str, status: int = 400, document: str | None = None):
        super().__init__(message)
        self.code = code
        self.status = status
        self.document = document


def respond(status: int, body: dict) -> dict:
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, ensure_ascii=False),
    }


def parse(event: dict) -> dict:
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    if len(raw.encode("utf-8")) > config.MAX_REQUEST_BYTES:
        raise BadRequest("too_large", "The photos are too large. Please try again.", 413)
    try:
        request = json.loads(raw)
    except json.JSONDecodeError:
        raise BadRequest("bad_json", "The request could not be read.")
    if not isinstance(request, dict):
        raise BadRequest("bad_json", "The request must be a JSON object.")
    if not isinstance(request.get("documents"), list) or not all(
        isinstance(d, dict) for d in request["documents"]
    ):
        raise BadRequest("bad_documents", "Documents must be a list of objects.")
    if request.get("scheme") not in config.SCHEMES:
        raise BadRequest("bad_scheme", "This scholarship is not supported yet.")
    if request.get("language") not in config.LANGUAGES:
        raise BadRequest("bad_language", "Language must be hi or en.")
    documents = request.get("documents") or []
    types = [d.get("type") for d in documents]
    if "aadhaar" not in types:
        raise BadRequest("missing_aadhaar", "An Aadhaar photo is required.")
    if len(types) < 2:
        raise BadRequest(
            "nothing_to_compare",
            "Add a photo of your marksheet or bank passbook to compare with your Aadhaar.",
        )
    if any(t not in config.DOCUMENT_TYPES for t in types) or len(set(types)) != len(types):
        raise BadRequest("bad_documents", "Each document type may appear once.")
    for d in documents:
        try:
            d["bytes"] = base64.b64decode(d.get("image") or "", validate=True)
        except ValueError:
            raise BadRequest("bad_image", f"The {d['type']} photo could not be read.", document=d["type"])
        if not d["bytes"]:
            raise BadRequest("bad_image", f"The {d['type']} photo is empty.", document=d["type"])
    return request


def _field_value(document: dict, field_name: str) -> str:
    fields = document.get("fields")
    field = fields.get(field_name) if isinstance(fields, dict) else None
    value = field.get("value") if isinstance(field, dict) else field
    return value if isinstance(value, str) else ""


def _field_reading(document: dict, field_name: str) -> str | None:
    fields = document.get("fields")
    field = fields.get(field_name) if isinstance(fields, dict) else None
    if not isinstance(field, dict):
        return "confident"
    reading = field.get("reading")
    return reading if isinstance(reading, str) else None


def compare(scheme: str, documents: list[dict]) -> list[dict]:
    reference = next(d for d in documents if d["type"] == "aadhaar")
    reference_name = _field_value(reference, "name")
    reference["identity"] = "same_person"
    comparisons = []

    for document in documents:
        if document["type"] == "aadhaar":
            continue

        name = _field_value(document, "name")
        name_person, name_reasons = person_view(reference_name, name)
        readings_confident = (
            _field_reading(reference, "name") == "confident"
            and _field_reading(document, "name") == "confident"
        )
        if not readings_confident and name_person is Person.DIFFERENT_PERSON:
            name_person = Person.UNCLEAR
            name_reasons = [Reason.NEAR_MATCH_CHECK_ORIGINAL]
        name_portal = portal_view(reference_name, name)
        name_verdict = Verdict(name_portal, name_person, name_reasons)
        name_fix = fix_direction(scheme, document["type"], "name", name_verdict)

        dob = compare_dob(reference, document)
        for record, normalized_value, precision in (
            (reference, dob.reference, dob.reference_precision),
            (document, dob.value, dob.precision),
        ):
            fields = record.get("fields")
            dob_field = fields.get("dob") if isinstance(fields, dict) else None
            if isinstance(dob_field, dict) and normalized_value is not None:
                dob_field["value"] = normalized_value
                dob_field["precision"] = precision
        identity = combine_identity(name_person, dob)
        document["identity"] = identity.value

        comparisons.append(
            {
                "document": document["type"],
                "field": "name",
                "reference": reference_name,
                "value": name,
                "portal": name_portal.value,
                "person": name_person.value,
                "reasons": [reason.value for reason in name_reasons],
                "fix": name_fix.__dict__ if name_fix else None,
            }
        )

        dob_fix = None
        if dob.status is DobStatus.DIFFERENT and dob.portal is not None:
            dob_verdict = Verdict(dob.portal, name_person, list(dob.reasons))
            dob_fix = fix_direction(scheme, document["type"], "dob", dob_verdict)

        comparisons.append(
            {
                "document": document["type"],
                "field": "dob",
                "reference": dob.reference,
                "value": dob.value,
                "reference_precision": dob.reference_precision,
                "precision": dob.precision,
                "portal": dob.portal.value if dob.portal is not None else None,
                "dob": dob.status.value,
                "reasons": [reason.value for reason in dob.reasons],
                "fix": dob_fix.__dict__ if dob_fix else None,
            }
        )

    return comparisons


def is_warmup(event) -> bool:
    body = (event or {}).get("body") or ""
    return len(body) < 64 and body.replace(" ", "") == '{"warm":true}'


def lambda_handler(event, context):
    started = time.monotonic()
    if is_warmup(event):
        return {"statusCode": 204, "headers": {"cache-control": "no-store"}, "body": ""}
    try:
        request = parse(event)
        with ThreadPoolExecutor(max_workers=len(request["documents"])) as pool:
            fields = list(
                pool.map(
                    lambda d: extract_fields(
                        d["type"],
                        d["bytes"],
                        started + config.OCR_BUDGET_SECONDS,
                        started + config.OCR_HARD_SECONDS,
                    ),
                    request["documents"],
                )
            )
        documents = [
            {"type": d["type"], "fields": f} for d, f in zip(request["documents"], fields)
        ]
        for d in documents:
            if not d["fields"]["name"]["value"]:
                raise BadRequest(
                    "unreadable",
                    f"We could not read the name on the {d['type']}. Please retake the photo in good light, with the whole document in the frame.",
                    document=d["type"],
                )
        comparisons = compare(request["scheme"], documents)
        text = explain(comparisons, request["language"])
        for comparison in comparisons:
            if comparison.get("fix"):
                comparison["fix"]["text"] = fix_sentence(comparison["fix"], request["language"]).strip() or None
                comparison["fix"]["texts"] = {
                    language: fix_sentence(comparison["fix"], language).strip() or None
                    for language in config.LANGUAGES
                }
        check_id = str(uuid.uuid4())
        result = {
            "checkId": check_id,
            "scheme": request["scheme"],
            "reference": "aadhaar",
            "documents": documents,
            "comparisons": comparisons,
            "explanation": {"language": request["language"], "text": text},
            "explanations": {language: explain(comparisons, language) for language in config.LANGUAGES},
        }
        result["expiresAt"] = save_result(check_id, result)
        log.info(json.dumps({
            "event": "check_done",
            "ms": int((time.monotonic() - started) * 1000),
            "documents": len(documents),
            "portal": [comparison["portal"] for comparison in comparisons],
            "identity": [document["identity"] for document in documents],
        }))
        return respond(200, result)
    except BadRequest as e:
        log.info(json.dumps({"event": "bad_request", "code": e.code}))
        body = {"error": e.code, "message": str(e)}
        if e.document:
            body["document"] = e.document
        return respond(e.status, body)
    except ImageUnreadable:
        log.info(json.dumps({"event": "bad_request", "code": "bad_image"}))
        return respond(400, {"error": "bad_image", "message": "A photo could not be read. Please retake it."})
    except NotImplementedError:
        return respond(501, {"error": "not_built_yet", "message": "This step is not built yet."})
    except Exception:
        log.exception("check_failed")
        return respond(502, {"error": "upstream_failed", "message": "Something went wrong. Please try again."})

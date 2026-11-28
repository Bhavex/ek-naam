import base64
import json
import logging
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from . import config
from .engine import fix_direction, person_view, portal_view
from .engine.verdicts import Verdict
from .explain import explain
from .extract import ImageUnreadable, extract_fields
from .store import save_result

log = logging.getLogger()
log.setLevel(logging.INFO)


class BadRequest(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.status = status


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
    if request.get("scheme") not in config.SCHEMES:
        raise BadRequest("bad_scheme", "This scholarship is not supported yet.")
    if request.get("language") not in config.LANGUAGES:
        raise BadRequest("bad_language", "Language must be hi or en.")
    documents = request.get("documents") or []
    types = [d.get("type") for d in documents]
    if "aadhaar" not in types:
        raise BadRequest("missing_aadhaar", "An Aadhaar photo is required.")
    if any(t not in config.DOCUMENT_TYPES for t in types) or len(set(types)) != len(types):
        raise BadRequest("bad_documents", "Each document type may appear once.")
    for d in documents:
        try:
            d["bytes"] = base64.b64decode(d.get("image") or "", validate=True)
        except ValueError:
            raise BadRequest("bad_image", f"The {d['type']} photo could not be read.")
        if not d["bytes"]:
            raise BadRequest("bad_image", f"The {d['type']} photo is empty.")
    return request


def compare(scheme: str, documents: list[dict]) -> list[dict]:
    reference = next(d for d in documents if d["type"] == "aadhaar")
    comparisons = []
    for d in documents:
        if d["type"] == "aadhaar":
            continue
        ref_name = reference["fields"]["name"]["value"]
        name = d["fields"]["name"]["value"]
        person, reasons = person_view(ref_name, name)
        verdict = Verdict(portal_view(ref_name, name), person, reasons)
        fix = fix_direction(scheme, d["type"], "name", verdict)
        comparisons.append(
            {
                "document": d["type"],
                "field": "name",
                "reference": ref_name,
                "value": name,
                "portal": verdict.portal.value,
                "person": verdict.person.value,
                "reasons": [r.value for r in verdict.reasons],
                "fix": fix.__dict__ if fix else None,
            }
        )
    return comparisons


def lambda_handler(event, context):
    started = time.monotonic()
    try:
        request = parse(event)
        with ThreadPoolExecutor(max_workers=len(request["documents"])) as pool:
            fields = list(
                pool.map(lambda d: extract_fields(d["type"], d["bytes"]), request["documents"])
            )
        documents = [
            {"type": d["type"], "fields": f} for d, f in zip(request["documents"], fields)
        ]
        for d in documents:
            if not d["fields"]["name"]["value"]:
                raise BadRequest("unreadable", f"The name on the {d['type']} could not be read. Please retake the photo.")
        comparisons = compare(request["scheme"], documents)
        text = explain(comparisons, request["language"])
        check_id = str(uuid.uuid4())
        result = {
            "checkId": check_id,
            "scheme": request["scheme"],
            "reference": "aadhaar",
            "documents": documents,
            "comparisons": comparisons,
            "explanation": {"language": request["language"], "text": text},
        }
        result["expiresAt"] = save_result(check_id, result)
        log.info(json.dumps({
            "event": "check_done",
            "ms": int((time.monotonic() - started) * 1000),
            "documents": len(documents),
            "portal": [c["portal"] for c in comparisons],
            "person": [c["person"] for c in comparisons],
        }))
        return respond(200, result)
    except BadRequest as e:
        log.info(json.dumps({"event": "bad_request", "code": e.code}))
        return respond(e.status, {"error": e.code, "message": str(e)})
    except ImageUnreadable:
        log.info(json.dumps({"event": "bad_request", "code": "bad_image"}))
        return respond(400, {"error": "bad_image", "message": "A photo could not be read. Please retake it."})
    except NotImplementedError:
        return respond(501, {"error": "not_built_yet", "message": "This step is not built yet."})
    except Exception:
        log.exception("check_failed")
        return respond(502, {"error": "upstream_failed", "message": "Something went wrong. Please try again."})

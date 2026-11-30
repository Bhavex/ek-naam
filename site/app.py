import base64
import gzip
import mimetypes
from pathlib import Path

ROOT = (Path(__file__).parent / "static").resolve()
TEXT_TYPES = ("text/", "application/javascript", "application/json", "image/svg+xml")
SECURITY_HEADERS = {
    "content-security-policy": (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; "
        "img-src 'self' data: blob:; "
        "connect-src 'self'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    ),
    "strict-transport-security": "max-age=31536000; includeSubDomains",
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "no-referrer",
    "permissions-policy": "geolocation=(), microphone=(), camera=(), payment=()",
}
NOT_FOUND = (
    "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
    "<title>Page not found | Ek Naam</title></head>"
    "<body style=\"font-family:sans-serif;max-width:560px;margin:15vh auto;padding:0 20px;color:#263744\">"
    "<h1>Page not found</h1><p>This page doesn't exist.</p>"
    "<p><a href=\"/\" style=\"color:#105865;font-weight:700\">Go to Ek Naam</a></p></body></html>"
)


def resolve(path: str) -> Path | None:
    relative = path.lstrip("/") or "index.html"
    target = (ROOT / relative).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        return None
    return target


def respond(status: int, body: bytes, content_type: str, cache: str, compress: bool = False) -> dict:
    headers = {**SECURITY_HEADERS, "content-type": content_type, "cache-control": cache}
    if compress and content_type.startswith(TEXT_TYPES) and len(body) > 1024:
        headers["content-encoding"] = "gzip"
        headers["vary"] = "accept-encoding"
        return {
            "statusCode": status,
            "headers": headers,
            "body": base64.b64encode(gzip.compress(body, 6)).decode("ascii"),
            "isBase64Encoded": True,
        }
    if content_type.startswith(TEXT_TYPES):
        return {"statusCode": status, "headers": headers, "body": body.decode("utf-8"), "isBase64Encoded": False}
    return {
        "statusCode": status,
        "headers": headers,
        "body": base64.b64encode(body).decode("ascii"),
        "isBase64Encoded": True,
    }


def handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    if method not in ("GET", "HEAD"):
        return respond(405, b"Method not allowed", "text/plain; charset=utf-8", "no-store")
    path = event.get("rawPath") or "/"
    target = resolve(path)
    if target is None:
        return respond(404, NOT_FOUND.encode("utf-8"), "text/html; charset=utf-8", "no-store")
    content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
    if content_type.startswith("text/") or content_type == "application/javascript":
        content_type += "; charset=utf-8"
    cache = "public, max-age=31536000, immutable" if path.startswith("/assets/") else "no-cache"
    accepts = (event.get("headers") or {}).get("accept-encoding", "")
    return respond(200, target.read_bytes(), content_type, cache, "gzip" in accepts)

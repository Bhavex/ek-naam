import io
import re
import time

from . import config

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
LATIN_WORD = re.compile(r"^[A-Za-z][A-Za-z.'\-]*$")
DATE = re.compile(r"(\d{1,2})\s*[/\-.]\s*(\d{1,2})\s*[/\-.]\s*(\d{4})")
NAME_LABEL = re.compile(
    r"(candidate|name\s*of\s*(the\s*)?(student|account)|holder|customer\s*name|"
    r"a/c\s*holder|^\W*name\b)",
    re.I,
)
NEXT_LINE_SKIP = re.compile(
    r"(date|birth|school|roll|account|ifsc|customer|branch|subject|result|sample)", re.I
)
CAPS_NAME = re.compile(r"^[A-Z][A-Z.'\-]*( [A-Z][A-Z.'\-]*){1,3}$")
CAPS_SKIP = re.compile(
    r"(IFSC|BRANCH|CUSTOMER|HOLDER|BOARD|EDUCATION|SECONDARY|SAMPLE|STATEMENT|MARKS|SCHOOL|SENIOR|EXAMINATION|"
    r"DOCUMENT|TESTING|SOFTWARE|CONTROLLER|BANK|PASSBOOK|SAVINGS|ACCOUNT|SUBJECT|"
    r"UNIVERSITY|CERTIFICATE|GOVERNMENT|INDIA|RESULT|PASS|ROLL|FATHER|MOTHER)"
)
NAME_SKIP = re.compile(r"(father|mother|guardian|school|institution|bank|branch|board)", re.I)
DOB_LABEL = re.compile(r"(date\s*of\s*birth|d\.?o\.?b\.?|जन्म)", re.I)
YEAR_LABEL = re.compile(r"year\s*of\s*birth|\byob\b|जन्म\s*वर्ष", re.IGNORECASE)
YEAR = re.compile(r"\b(19\d{2}|20\d{2})\b")
STRIP = re.compile(r"[^A-Za-zऀ-ॿ.'\- ]")


class ImageUnreadable(Exception):
    pass


def preprocess(image: bytes):
    from PIL import Image, ImageOps

    try:
        img = Image.open(io.BytesIO(image))
        img = ImageOps.exif_transpose(img).convert("L")
    except (OSError, ValueError):
        raise ImageUnreadable()
    img = ImageOps.autocontrast(img)
    if img.width > 1800 or img.width < 1200:
        scale = 1600 / img.width
        img = img.resize((1600, int(img.height * scale)), Image.LANCZOS)
    return img


def read_lines(image: bytes) -> list[dict]:
    return read_lines_from(preprocess(image))


def read_lines_from(img, psm: int = 6, timeout: float | None = None) -> list[dict]:
    import pytesseract

    data = pytesseract.image_to_data(
        img,
        lang="eng+hin",
        config=f"--psm {psm}",
        output_type=pytesseract.Output.DICT,
        timeout=timeout or 0,
    )
    grouped: dict[tuple, list[tuple[str, float, tuple]]] = {}
    for i, text in enumerate(data["text"]):
        text = text.strip()
        conf = float(data["conf"][i])
        if not text or conf < 0:
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        box = (data["left"][i], data["top"][i], data["width"][i], data["height"][i])
        grouped.setdefault(key, []).append((text, conf, box))
    return [make_line(words) for words in grouped.values()]


def make_line(items: list[tuple[str, float, tuple]]) -> dict:
    words = [(t, c) for t, c, _ in items]
    return {
        "text": " ".join(w for w, _ in words),
        "conf": min(c for _, c in words),
        "words": words,
        "boxes": [b for _, _, b in items],
    }


def after_colon(line: dict) -> tuple[str, float]:
    words = line.get("words") or []
    for i, (w, _) in enumerate(words):
        if ":" in w or "：" in w:
            head, _, tail = w.partition(":")
            rest = ([(tail, words[i][1])] if tail.strip() else []) + words[i + 1:]
            if rest:
                return " ".join(t for t, _ in rest), min(c for _, c in rest)
            return "", 0.0
    return "", 0.0


def date_conf(line: dict) -> float:
    words = [(w, c) for w, c in line.get("words") or [] if re.search(r"\d", w)]
    return min((c for _, c in words), default=line["conf"])


def clean_name(text: str) -> str:
    return re.sub(r"\s+", " ", STRIP.sub(" ", text)).strip(" .-'")


def parse_date(text: str) -> str | None:
    m = DATE.search(text)
    if not m:
        return None
    day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not (1 <= day <= 31 and 1 <= month <= 12 and 1900 <= year <= 2100):
        return None
    return f"{year:04d}-{month:02d}-{day:02d}"


def trim_noise(value: str) -> str:
    words = value.split()
    while len(words) > 2 and len(words[0]) <= 2 and "." not in words[0] and not words[0].isupper():
        words = words[1:]
    while (
        len(words) > 2
        and len(words[-1]) <= 2
        and "." not in words[-1]
        and not words[-1].isupper()
        and all(word.isupper() for word in words[:-1])
    ):
        words = words[:-1]
    return " ".join(words)


def plausible(value: str) -> bool:
    words = value.split()
    letters = sum(len(re.sub(r"[^A-Za-z\u0900-\u097F]", "", w)) for w in words)
    solid = sum(
        len(re.sub(r"[^A-Za-z\u0900-\u097F]", "", w))
        for w in words
        if len(re.sub(r"[^A-Za-z\u0900-\u097F]", "", w)) >= 3
    )
    mixed = re.search(r"[\u0900-\u097F]", value) and re.search(r"[A-Za-z]", value)
    return (
        letters >= 3
        and solid / letters >= 0.7
        and not mixed
        and not re.search(r"(.)\1\1", value.lower())
    )


def name_field(value: str | None, conf: float) -> dict:
    if value:
        value = trim_noise(value)
        if not plausible(value) or CAPS_SKIP.search(value.upper()):
            value = None
    return field(value, conf)


def field(value: str | None, conf: float) -> dict:
    if not value:
        return {"value": None, "reading": "check"}
    reading = "confident" if conf >= config.READING_CONFIDENCE_MIN else "check"
    return {"value": value, "reading": reading}


def is_latin_name(text: str) -> bool:
    words = clean_name(text).split()
    return len(words) >= 2 and all(LATIN_WORD.match(w) for w in words)


def find_dob(lines: list[dict]) -> tuple[int, str | None]:
    for i, line in enumerate(lines):
        if DOB_LABEL.search(line["text"]):
            d = parse_date(line["text"])
            if d:
                return i, d
            if i + 1 < len(lines):
                d = parse_date(lines[i + 1]["text"])
                if d:
                    return i + 1, d
    for i, line in enumerate(lines):
        d = parse_date(line["text"])
        if d:
            return i, d
    for i, line in enumerate(lines):
        if YEAR_LABEL.search(line["text"]):
            for text in (line["text"], lines[i + 1]["text"] if i + 1 < len(lines) else ""):
                m = YEAR.search(YEAR_LABEL.sub("", text))
                if m:
                    return i, m.group(1)
    return -1, None


def value_after_label(lines: list[dict], index: int) -> tuple[str, float]:
    tail, tail_conf = after_colon(lines[index])
    if clean_name(tail):
        return clean_name(tail), tail_conf
    if index + 1 < len(lines):
        nxt = clean_name(lines[index + 1]["text"])
        if len(nxt.split()) >= 2 and not NEXT_LINE_SKIP.search(nxt):
            return nxt, lines[index + 1]["conf"]
    return "", 0.0


def pick_aadhaar(lines: list[dict]) -> dict:
    dob_index, dob = find_dob(lines)
    name, conf = "", 0.0
    hindi, hindi_conf = "", 0.0
    start = dob_index if dob_index >= 0 else len(lines)
    for j in range(start - 1, max(start - 5, -1), -1):
        text = lines[j]["text"]
        if is_latin_name(text) and not name:
            name, conf = clean_name(text), lines[j]["conf"]
        elif DEVANAGARI.search(text) and not hindi:
            hindi, hindi_conf = clean_name(text), lines[j]["conf"]
    if not name and hindi:
        name, conf = hindi, hindi_conf
    return {"name": name_field(name, conf), "dob": field(dob, date_conf(lines[dob_index]) if dob else 0.0)}


def pick_labelled(lines: list[dict]) -> dict:
    name, conf = "", 0.0
    for i, line in enumerate(lines):
        if NAME_LABEL.search(line["text"]) and not NAME_SKIP.search(line["text"]):
            name, conf = value_after_label(lines, i)
            if name:
                break
    if not name:
        for line in lines:
            text = clean_name(line["text"]).upper() if line["text"].isupper() else ""
            if text and CAPS_NAME.match(text) and not CAPS_SKIP.search(text):
                name, conf = clean_name(line["text"]), min(line["conf"], 85.0)
                break
    dob_index, dob = find_dob(lines)
    return {"name": name_field(name, conf), "dob": field(dob, date_conf(lines[dob_index]) if dob else 0.0)}


def pick_fields(document_type: str, lines: list[dict]) -> dict:
    if document_type == "aadhaar":
        return pick_aadhaar(lines)
    return pick_labelled(lines)


def reread_date(img, box) -> str | None:
    import pytesseract

    left, top, width, height = box
    pad = max(6, height // 2)
    crop = img.crop(
        (max(left - pad, 0), max(top - pad, 0), left + width + pad, top + height + pad)
    )
    scale = max(1, 60 // max(height, 1))
    if scale > 1:
        crop = crop.resize((crop.width * scale, crop.height * scale))
    text = pytesseract.image_to_string(
        crop, lang="eng", config="--psm 7 -c tessedit_char_whitelist=0123456789/-."
    )
    return parse_date(text)


def confirm_dob(img, lines: list[dict], fields: dict) -> None:
    dob = fields["dob"]
    if not dob["value"] or dob["reading"] == "confident":
        return
    for line in lines:
        for (word, _), box in zip(line.get("words", []), line.get("boxes", [])):
            if parse_date(word) == dob["value"] and reread_date(img, box) == dob["value"]:
                dob["reading"] = "confident"
                return


def extract_fields(
    document_type: str,
    image: bytes,
    deadline: float | None = None,
    hard_deadline: float | None = None,
) -> dict:
    img = preprocess(image)
    best = None
    for psm in (6, 4, 11):
        now = time.monotonic()
        if best is not None and deadline is not None and now > deadline:
            break
        remaining = None if hard_deadline is None else hard_deadline - now
        if remaining is not None and remaining < 1:
            break
        try:
            lines = read_lines_from(img, psm, timeout=remaining)
        except RuntimeError:
            break
        fields = pick_fields(document_type, lines)
        if best is None or (fields["name"]["value"] and not best[1]["name"]["value"]):
            best = (lines, fields)
        if fields["name"]["value"] and fields["dob"]["value"] is not None:
            best = (lines, fields)
            break
        if document_type == "passbook" and fields["name"]["value"]:
            best = (lines, fields)
            break
    if best is None:
        return pick_fields(document_type, [])
    lines, fields = best
    if deadline is None or time.monotonic() < deadline:
        try:
            confirm_dob(img, lines, fields)
        except RuntimeError:
            pass
    return fields

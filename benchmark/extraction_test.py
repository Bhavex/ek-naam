"""Extraction + verdict test against the live Ek Naam API.

Sends each synthetic student's documents to POST /check and compares what the
app read and decided against synthetic-docs/sets.csv (the answer key).

Usage:
    python3 benchmark/extraction_test.py --dry-run            # check files, send nothing
    python3 benchmark/extraction_test.py --url https://<api>/check
    python3 benchmark/extraction_test.py --url ... --only photos

Writes benchmark/extraction_results.csv (one row per document read) and prints
a markdown summary you can paste into the Evidence table.
Needs: pip install pillow requests
"""
import argparse
import base64
import csv
import io
import re
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "synthetic-docs"
PHOTOS = DOCS / "photos"
OUT = Path(__file__).resolve().parent / "extraction_results.csv"
MAX_BYTES = 950_000  # contract: each image under 1 MB


def load_key():
    rows = list(csv.DictReader(open(DOCS / "sets.csv", encoding="utf-8")))
    return {r["file"]: r for r in rows}


def load_photos():
    p = PHOTOS / "photos.csv"
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []


def build_runs(key, photos, only):
    """One run = one POST /check: an Aadhaar plus that student's other documents."""
    by_set = {}
    for f, r in key.items():
        by_set.setdefault(r["set"], []).append(r)
    runs = []
    for s, rows in sorted(by_set.items()):
        others = [r for r in rows if r["document"] != "aadhaar"]
        for a in [r for r in rows if r["document"] == "aadhaar"]:
            if only in (None, "clean"):
                runs.append({"name": f"{s} clean ({a['watermark']} watermark)",
                             "kind": "clean",
                             "docs": [(a, DOCS / a["file"])] + [(o, DOCS / o["file"]) for o in others]})
    if only in (None, "photos") and photos:
        by_src = {}
        for p in photos:
            by_src.setdefault(p["source_file"], []).append(p)
        for s in sorted(by_set):
            rows = by_set[s]
            aad = [r for r in rows if r["document"] == "aadhaar"]
            oth = [r for r in rows if r["document"] != "aadhaar"]
            oth_photos = [(o, PHOTOS / by_src[o["file"]][0]["photo"], by_src[o["file"]][0]["conditions"])
                          for o in oth if o["file"] in by_src]
            for a in aad:
                for p in by_src.get(a["file"], []):
                    runs.append({"name": f"{s} photos ({p['photo']})", "kind": "photo",
                                 "docs": [(a, PHOTOS / p["photo"])] + [(o, path) for o, path, _ in oth_photos],
                                 "conditions": {a["file"]: p["conditions"], **{o["file"]: c for o, _, c in oth_photos}}})
    return runs


def encode(path):
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    side, q = 2000, 85
    while True:
        im = img.copy()
        im.thumbnail((side, side))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q)
        if buf.tell() <= MAX_BYTES or side < 600:
            return base64.b64encode(buf.getvalue()).decode()
        side, q = int(side * 0.85), max(60, q - 5)


def norm_name(s):
    s = unicodedata.normalize("NFC", s or "").strip().lower()
    return re.sub(r"\s+", " ", re.sub(r"[.,]", " ", s)).strip()


def norm_dob(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    return s


def dob_verdict_ok(expected, cmp):
    if expected == "not_printed":
        return cmp is None or cmp.get("portal") is None
    if cmp is None:
        return False
    reasons = cmp.get("reasons") or []
    if expected in ("match", "dob_format"):
        # same date written differently: portals normalise dates, so "match" is the right verdict
        return cmp.get("portal") == "match"
    # dob_different: the engine may label it more precisely as day_month_swapped
    return cmp.get("portal") != "match" and bool({"dob_different", "day_month_swapped"} & set(reasons))


def score(run, resp):
    """Return one result row per document in the run."""
    read = {d["type"]: d.get("fields", {}) for d in resp.get("documents", [])}
    cmps = {(c["document"], c["field"]): c for c in resp.get("comparisons", [])}
    rows = []
    for key_row, _ in run["docs"]:
        t = key_row["document"]
        f = read.get(t, {})
        got_name = (f.get("name") or {}).get("value", "")
        got_dob = (f.get("dob") or {}).get("value", "")
        expected_names = {norm_name(key_row["name_printed"])}
        if key_row.get("name_printed_hindi"):
            expected_names.add(norm_name(key_row["name_printed_hindi"]))
        row = {
            "run": run["name"], "kind": run["kind"], "file": key_row["file"], "document": t,
            "conditions": run.get("conditions", {}).get(key_row["file"], "clean image"),
            "expected_name": key_row["name_printed"], "read_name": got_name,
            "name_read_ok": norm_name(got_name) in expected_names,
            "expected_dob": key_row["dob_printed"], "read_dob": got_dob,
            "dob_read_ok": (norm_dob(got_dob) == norm_dob(key_row["dob_printed"])) if key_row["dob_printed"] else (got_dob in ("", None)),
            "name_reading": (f.get("name") or {}).get("reading", ""),
            "expected_person": key_row["expected_name"], "got_person": "", "person_ok": "",
            "expected_dob_verdict": key_row["expected_dob"], "dob_verdict_ok": "",
        }
        if t != "aadhaar":
            c = cmps.get((t, "name"))
            row["got_person"] = c.get("person", "") if c else ""
            row["person_ok"] = row["got_person"] == key_row["expected_name"]
            row["dob_verdict_ok"] = dob_verdict_ok(key_row["expected_dob"], cmps.get((t, "dob")))
        rows.append(row)
    return rows


def pct(rows, col):
    vals = [r[col] for r in rows if r[col] != ""]
    return f"{sum(bool(v) for v in vals)}/{len(vals)}" if vals else "-"


def summary(rows, times):
    out = ["| Test set | Name read correctly | DOB read correctly | Same/different-person verdict right | DOB verdict right |",
           "|---|---|---|---|---|"]
    for kind, label in (("clean", "Clean images"), ("photo", "Phone photos")):
        rs = [r for r in rows if r["kind"] == kind]
        # each marksheet/passbook image is sent once per Aadhaar variant: count each image's reading once
        seen, uniq = set(), []
        for r in rs:
            if (r["file"], r["conditions"]) not in seen:
                seen.add((r["file"], r["conditions"]))
                uniq.append(r)
        if rs:
            out.append(f"| {label} | {pct(uniq, 'name_read_ok')} | {pct(uniq, 'dob_read_ok')} | {pct(rs, 'person_ok')} | {pct(rs, 'dob_verdict_ok')} |")
    if times:
        ts = sorted(times)
        out.append(f"\nResponse time: median {ts[len(ts)//2]:.1f}s, slowest {ts[-1]:.1f}s over {len(ts)} checks.")
    fails = [r for r in rows if r["name_read_ok"] is False or r["person_ok"] is False]
    if fails:
        out.append("\nFailures (look at conditions before blaming the engine):")
        for r in fails:
            out.append(f"- {r['file']} [{r['conditions']}]: read '{r['read_name']}', verdict '{r['got_person']}' (expected {r['expected_person']})")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", help="full POST /check URL")
    ap.add_argument("--only", choices=["clean", "photos"])
    ap.add_argument("--language", default="en", choices=["en", "hi"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    key, photos = load_key(), load_photos()
    runs = build_runs(key, photos, a.only)
    missing = [str(p) for r in runs for _, p in r["docs"] if not p.exists()]
    print(f"{len(runs)} checks planned, {sum(len(r['docs']) for r in runs)} documents.")
    if missing:
        sys.exit("Missing files:\n" + "\n".join(missing))
    if a.dry_run:
        for r in runs:
            print(" -", r["name"], "->", ", ".join(p.name for _, p in r["docs"]))
        return
    if not a.url:
        sys.exit("Give --url, or use --dry-run.")

    import requests
    rows, times = [], []
    for i, run in enumerate(runs, 1):
        body = {"scheme": "pm-usp-csss", "language": a.language,
                "documents": [{"type": k["document"], "image": encode(p)} for k, p in run["docs"]]}
        t0 = time.time()
        try:
            res = requests.post(a.url, json=body, timeout=90)
            dt = time.time() - t0
            if res.status_code != 200:
                print(f"[{i}/{len(runs)}] {run['name']}: HTTP {res.status_code} {res.text[:200]}")
                continue
            times.append(dt)
            rows += score(run, res.json())
            print(f"[{i}/{len(runs)}] {run['name']}: ok in {dt:.1f}s")
        except requests.RequestException as e:
            print(f"[{i}/{len(runs)}] {run['name']}: {e}")
        time.sleep(1)  # be gentle with the free tier

    if rows:
        with open(OUT, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"\nSaved {OUT}\n")
        print(summary(rows, times))


if __name__ == "__main__":
    main()

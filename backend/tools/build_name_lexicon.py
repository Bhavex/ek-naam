#!/usr/bin/env python3
"""Build the compact offline name-attestation database from Wikidata Names."""

from __future__ import annotations

import argparse
import csv
import gzip
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unicodedata
from urllib.request import urlopen


BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT / "src"))
from ek_naam.engine.person import _cross_script_form, _romanize  # noqa: E402


SOURCES = {
    "given": "https://names.toolforge.org/downloads/givennames.csv.gz",
    "family": "https://names.toolforge.org/downloads/familynames.csv.gz",
}
OUTPUT = BACKEND_ROOT / "src" / "ek_naam" / "engine" / "data" / "name_tokens.sqlite3"
TOKEN_SPLIT = re.compile(r"[^\w\s]", re.UNICODE)
MAX_SOURCE_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_SOURCE_ROWS = 2_000_000
MAX_SOURCE_NAME_CHARS = 512


def _download(url: str, destination: Path) -> None:
    downloaded = 0
    with urlopen(url, timeout=60) as response, destination.open("wb") as output:
        while block := response.read(1024 * 1024):
            downloaded += len(block)
            if downloaded > MAX_SOURCE_ARCHIVE_BYTES:
                raise ValueError("Name source archive exceeds the configured size limit")
            output.write(block)


def _attested_tokens(source_path: Path):
    with gzip.open(source_path, "rt", encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        if not rows.fieldnames or "Name" not in rows.fieldnames:
            raise ValueError(f"{source_path} has no Name column")
        csv.field_size_limit(MAX_SOURCE_NAME_CHARS * 4)
        for row_number, row in enumerate(rows, start=1):
            if row_number > MAX_SOURCE_ROWS:
                raise ValueError("Name source contains more rows than the configured limit")
            raw_name = row["Name"] or ""
            if len(raw_name) > MAX_SOURCE_NAME_CHARS:
                continue
            name = unicodedata.normalize("NFKC", raw_name).casefold()
            name, _ = _romanize(name)
            for token in TOKEN_SPLIT.sub(" ", name).casefold().split():
                canonical = _cross_script_form(token)
                if len(canonical) >= 2 and canonical.isascii() and canonical.isalpha():
                    yield canonical


def build(given_path: Path, family_path: Path, output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        prefix="name_tokens_", suffix=".sqlite3", dir=output_path.parent, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)

    try:
        connection = sqlite3.connect(temporary_path)
        connection.execute("PRAGMA journal_mode = OFF")
        connection.execute("PRAGMA synchronous = OFF")
        connection.execute(
            "CREATE TABLE name_tokens (token TEXT PRIMARY KEY) WITHOUT ROWID"
        )
        for source_path in (given_path, family_path):
            batch = []
            for token in _attested_tokens(source_path):
                batch.append((token,))
                if len(batch) >= 10_000:
                    connection.executemany(
                        "INSERT OR IGNORE INTO name_tokens(token) VALUES (?)", batch
                    )
                    batch.clear()
            if batch:
                connection.executemany(
                    "INSERT OR IGNORE INTO name_tokens(token) VALUES (?)", batch
                )
        count = connection.execute("SELECT COUNT(*) FROM name_tokens").fetchone()[0]
        connection.commit()
        connection.execute("PRAGMA optimize")
        connection.close()
        os.replace(temporary_path, output_path)
        return count
    finally:
        temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--given", type=Path, help="path to givennames.csv.gz")
    parser.add_argument("--family", type=Path, help="path to familynames.csv.gz")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    arguments = parser.parse_args()
    if bool(arguments.given) != bool(arguments.family):
        parser.error("--given and --family must be supplied together")

    with tempfile.TemporaryDirectory(prefix="eknaam-lexicon-") as temp_dir:
        temp = Path(temp_dir)
        if arguments.given:
            given_path, family_path = arguments.given, arguments.family
        else:
            given_path, family_path = temp / "given.csv.gz", temp / "family.csv.gz"
            _download(SOURCES["given"], given_path)
            _download(SOURCES["family"], family_path)
        count = build(given_path, family_path, arguments.output.resolve())
    print(f"Built {count:,} normalized name tokens at {arguments.output.resolve()}")


if __name__ == "__main__":
    main()

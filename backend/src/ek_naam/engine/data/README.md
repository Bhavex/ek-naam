# Offline name attestation data

`name_tokens.sqlite3` contains normalized, distinct name tokens extracted from
Wikidata Names' `givennames.csv.gz` and `familynames.csv.gz` bulk files. The
source files cover Wikidata name entries across languages. Only normalized
Latin-script tokens are retained; the source archives are not included.

- Data source: <https://names.toolforge.org/> and <https://github.com/brawer/wikidata-names>
- Data license: CC0-1.0
- Snapshot downloaded: 2026-11-29
- Rebuild: `python tools/build_name_lexicon.py`

The lexicon is used only as positive evidence for a one-letter near match. If
both unmatched name parts are attested, the engine may call them different
names. If either is absent, the result stays unclear: absence is not proof that
a spelling is invalid. The lexicon does not identify people, determine surname
position, or override DOB/name signal rules.

The source has no gender, region, token-role, or population-frequency data.
An attested token therefore does not establish a person's gender or whether
that token is a given name, title, middle name, or surname. Gender inference
is not performed from this lexicon.

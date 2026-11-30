# API contract

This is the agreement between the frontend (Workstream 3), the AWS pipeline (Workstream 1) and the name engine (Workstream 2). The team approved the DOB comparison rows and statuses described below.

Change this shared contract only after telling the whole team.

## POST /check

### Request

~~~json
{
  "scheme": "pm-usp-csss",
  "language": "hi",
  "documents": [
    { "type": "aadhaar", "image": "<base64 JPEG, under 1 MB>" },
    { "type": "marksheet", "image": "<base64 JPEG, under 1 MB>" },
    { "type": "passbook", "image": "<base64 JPEG, under 1 MB>" }
  ]
}
~~~

- scheme: only pm-usp-csss for now.
- language: hi or en.
- type: aadhaar, marksheet or passbook. Aadhaar is required; it is the reference.
- The browser shrinks each photo before sending. The whole request must stay under 5 MB.

### Response 200

~~~json
{
  "checkId": "3f1c9a2e-8b7d-4c1a-9e2f-1a2b3c4d5e6f",
  "scheme": "pm-usp-csss",
  "reference": "aadhaar",
  "documents": [
    {
      "type": "aadhaar",
      "identity": "same_person",
      "fields": {
        "name": { "value": "Pooja Kumari", "reading": "confident" },
        "dob": { "value": "2006-08-05", "precision": "day", "reading": "confident" }
      }
    },
    {
      "type": "marksheet",
      "identity": "unclear",
      "fields": {
        "name": { "value": "Puja Kumari", "reading": "confident" },
        "dob": { "value": "2006-05-08", "precision": "day", "reading": "confident" }
      }
    },
    {
      "type": "passbook",
      "identity": "same_person",
      "fields": {
        "name": { "value": "Pooja Kumari", "reading": "confident" }
      }
    }
  ],
  "comparisons": [
    {
      "document": "marksheet",
      "field": "name",
      "reference": "Pooja Kumari",
      "value": "Puja Kumari",
      "portal": "will_likely_fail",
      "person": "same_person",
      "reasons": ["phonetic_variant"],
      "fix": {
        "change": "aadhaar",
        "source": "PM-USP CSSS FAQ Q15a",
        "binding": true
      }
    },
    {
      "document": "marksheet",
      "field": "dob",
      "reference": "2006-08-05",
      "value": "2006-05-08",
      "reference_precision": "day",
      "precision": "day",
      "portal": "will_likely_fail",
      "dob": "different",
      "reasons": ["day_month_swapped"],
      "fix": {
        "change": "verify the DD/MM order against the original document before correcting any DOB record",
        "source": "General recommendation; the FAQ does not specify which DOB is correct",
        "binding": false
      }
    },
    {
      "document": "passbook",
      "field": "dob",
      "reference": "2006-08-05",
      "value": null,
      "reference_precision": "day",
      "precision": null,
      "portal": null,
      "dob": "not_printed",
      "reasons": [],
      "fix": null
    }
  ],
  "explanation": {
    "language": "hi",
    "text": "<plain-language fix plan>"
  },
  "expiresAt": "2026-11-29T10:00:00Z"
}
~~~

### Comparison and identity rules

- comparisons has one row per field (name and dob) for every non-Aadhaar document. A DOB row is always present, including for passbooks.
- Each document includes an identity summary relative to the Aadhaar reference. The Aadhaar reference is same_person relative to itself.
- A name part that differs by one added, dropped, substituted, or adjacent-swapped letter is a near match only when every other name part matches exactly. Return person=unclear with reason near_match_check_original; never promote it to same_person by phonetic similarity or DOB. The portal result remains will_likely_fail because its name check is strict, and the fix says “Check the spelling on your original document.”
- A whole name part with a larger difference, such as Aman versus Amit, can be different_person. Approved equivalents such as Puja/Pooja, Kr./Kumar, and Mohd/Mohammad remain eligible for same_person.
- DOB parser output contains value and precision. Full dates are normalized to ISO YYYY-MM-DD with precision day. Dates read from Indian documents are parsed as DD/MM/YYYY; for example, 01/02/2006 means 1 February 2006.
- A year-only value such as 2005, Year of Birth: 2005, or जन्म वर्ष: 2005 is normalized to {"value": "2005", "precision": "year"}. Full dates use precision day.
- Two full dates that agree are match; differing full dates are different. Two year-only values with the same year are year_only, never match; the year agrees but the full DOB cannot be checked. Two year-only values with different years are different with reason dob_different.
- A year-only value compared with a full date is year_only with portal null and fix null, regardless of whether the years agree. The available precision cannot confirm a full-date match or mismatch.
- Every DOB comparison row includes reference_precision and precision; these describe the reference and compared value, respectively. Use null when that side has no parsed DOB.
- Examples: two values of 2005 produce dob=year_only, portal=null, and no fix. Values 2005 and 2006 produce dob=different, reason dob_different, and portal=will_likely_fail. A year-only value of 2005 compared with full date 2006-02-01 remains dob=year_only with portal=null.
- If only the day and month are swapped for two full dates, include day_month_swapped; the portal result is will_likely_fail, and document identity is unclear.
- Full DOB identity signals combine with name as follows: matching name plus matching DOB gives same_person; different-person name plus differing DOB gives different_person; conflicting signals give unclear. DOB never decides identity by itself. A year-only result never promotes unclear to same_person. Equal or incomparable year-only data leaves the name identity unchanged. Different years on two year-only values can reduce a same_person name result to unclear, but do not change an already unclear or different_person name result.
- not_printed means the document type (passbook) does not show DOB. unreadable means DOB is printed but its OCR reading confidence is too low or the date cannot be parsed. missing means DOB is expected on that document but was not found.
- For year_only, not_printed, unreadable and missing DOB rows, portal is null and fix is null. A day/month-swapped full-date difference gets a non-binding date-order review suggestion. The frontend shows Not checked in grey for a null portal result. For full-date match, portal is match; for different, portal is will_likely_fail.
- If a same full date is represented in different textual formats, use dob_format as the reason.

### Allowed values

| Field | Values |
| --- | --- |
| `field` | `name`, `dob` |
| `reading` | `confident`, `check`, `typed` |
| `precision` | `day`, `year`, `null` (DOB value precision) |
| `reference_precision` | `day`, `year`, `null` (reference DOB precision) |
| `portal` | `match`, `will_likely_fail`, or `null` when comparison is unavailable or inconclusive |
| `person` | `same_person`, `unclear`, `different_person` (name row) |
| `identity` | `same_person`, `unclear`, `different_person` (document summary) |
| `dob` | `match`, `different`, `year_only`, `not_printed`, `unreadable`, `missing` (DOB row) |
| `reasons` | `case_or_spacing`, `honorific`, `abbreviation`, `phonetic_variant`, `word_order`, `initial_only`, `missing_part`, `script_difference`, `different_name`, `dob_format`, `dob_different`, `day_month_swapped`, `near_match_check_original` |
| `fix` | object or `null` |
| `fix.binding` | `true` when the direction comes from the scheme's official FAQ, `false` when it is only a suggestion |

### Errors

| Status | When | Body |
| --- | --- | --- |
| `400` | Missing Aadhaar, unknown document type, bad image | `{ "error": "<code>", "message": "<plain words>" }` |
| `413` | Request over 5 MB | same shape |
| `502` | Unexpected failure while reading or saving | same shape |

## Rules everyone follows

- No real person's documents anywhere: not in tests, not in the repo, not in the demo.
- Never log names, dates of birth, Aadhaar digits or images. Log timings and verdict types only.
- Images are never written to disk or S3.
- The Aadhaar number never appears in a response; only `XXXX XXXX 1234` if needed.

### Notes

- A DOB printed as a year only is `year_only`: a matching year is never reported as `match`, and a different year is `dob_different`.
- A DOB never decides identity on its own.
- `typed` means the applicant typed the value after the photo could not be read; it is shown to the applicant but never treated as read from the document.
- What is stored: DynamoDB keeps only verdicts, reasons and an expiry (1 hour). Names, dates of birth, images and the explanation text are never stored.

- `nothing_to_compare` (400): only an Aadhaar was sent. At least one of marksheet or passbook is required.
- `fix.text`: the fix sentence in the request language, ready to show. `fix.change` stays the machine value.
- `explanations`: `{hi, en}`, the explanation in both languages. `fix.texts`: `{hi, en}`, the fix sentence in both languages, so the app can switch language without a new check.

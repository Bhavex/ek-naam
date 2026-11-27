# API contract

This is the agreement between the frontend (Workstream 3), the AWS pipeline (Workstream 1) and the name engine (Workstream 2). Change it only after telling the whole team.

## `POST /check`

### Request

```json
{
  "scheme": "pm-usp-csss",
  "language": "hi",
  "documents": [
    { "type": "aadhaar", "image": "<base64 JPEG, under 1 MB>" },
    { "type": "marksheet", "image": "<base64 JPEG, under 1 MB>" },
    { "type": "passbook", "image": "<base64 JPEG, under 1 MB>" }
  ]
}
```

- `scheme`: only `pm-usp-csss` for now.
- `language`: `hi` or `en`.
- `type`: `aadhaar`, `marksheet` or `passbook`. Aadhaar is required; it is the reference.
- The browser shrinks each photo before sending. The whole request must stay under 5 MB.

### Response `200`

```json
{
  "checkId": "3f1c9a2e-8b7d-4c1a-9e2f-1a2b3c4d5e6f",
  "scheme": "pm-usp-csss",
  "reference": "aadhaar",
  "documents": [
    {
      "type": "aadhaar",
      "fields": {
        "name": { "value": "Pooja Kumari", "reading": "confident" },
        "dob": { "value": "2005-03-14", "reading": "confident" }
      }
    },
    {
      "type": "marksheet",
      "fields": {
        "name": { "value": "Puja Kumari", "reading": "confident" },
        "dob": { "value": "2005-03-14", "reading": "confident" }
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
    }
  ],
  "explanation": {
    "language": "hi",
    "text": "<plain-language fix plan>",
    "audio": "<base64 MP3 from Polly>"
  },
  "expiresAt": "2026-11-29T10:00:00Z"
}
```

### Allowed values

| Field | Values |
| --- | --- |
| `reading` | `confident`, `check` |
| `portal` | `match`, `will_likely_fail` |
| `person` | `same_person`, `unclear`, `different_person` |
| `reasons` | `case_or_spacing`, `honorific`, `abbreviation`, `phonetic_variant`, `word_order`, `initial_only`, `missing_part`, `script_difference`, `different_name`, `dob_format`, `dob_different` |
| `fix.binding` | `true` when the direction comes from the scheme's official FAQ, `false` when it is only a suggestion |

### Errors

| Status | When | Body |
| --- | --- | --- |
| `400` | Missing Aadhaar, unknown document type, bad image | `{ "error": "<code>", "message": "<plain words>" }` |
| `413` | Request over 5 MB | same shape |
| `502` | Bedrock or Textract failed | same shape |

## Rules everyone follows

- No real person's documents anywhere: not in tests, not in the repo, not in the demo.
- Never log names, dates of birth, Aadhaar digits or images. Log timings and verdict types only.
- Images are never written to disk or S3.
- The Aadhaar number never appears in a response; only `XXXX XXXX 1234` if needed.

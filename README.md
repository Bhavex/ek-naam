# Ek Naam

**See what the scholarship portal sees, before you submit.**

Ek Naam reads the name and date of birth on a student's Aadhaar, 12th marksheet and bank passbook, and shows two verdicts for every difference: what a strict portal check will do (portal view), and whether it is still the same person (person view). It then explains which document to correct, using the scheme's official FAQ where one exists, in Hindi or English, read aloud.

Built for the Campus to Cloud Hackathon (AWS, Techfest IIT Bombay). First target: NSP One-Time Registration and the PM-USP Central Sector Scholarship.

**Try it on a phone:** https://oixqc0618g.execute-api.ap-southeast-2.amazonaws.com/ (no login; use the sample documents in `synthetic-docs/`).

## Results

| What we measured | Result |
| --- | --- |
| Anonymous survey, 48 students (46 complete) | About 1 in 6 have a name spelled differently across Aadhaar, marksheet and passbook; 1 in 5 had a form or KYC delayed or rejected by a mismatch; 57% would use a free pre-check and 22% maybe ([responses](https://docs.google.com/spreadsheets/d/1QgR1gHZNBpdxdcLlKl7K9QBW659C33ptdlRUp3uo_5A/edit?usp=sharing)) |
| Name engine, 60 tuning pairs | 60/60 (exact match 20/60, fuzzy match 12/60) |
| Name engine, 20 unseen pairs written after tuning and never shown to the engine's author | 14/20 (exact 6/20, fuzzy 5/20), zero false "same person" |
| Live API, 14 clean document sets | 14/14 completed, about 16 s median to the result; name 26/28, date of birth 27/28, same-person verdict 26/28 |
| Live API, 16 phone photos of a screen | None crashed or timed out; 3 read in 30–40 s including upload, 13 asked for a retake instead of guessing |

Details: [benchmark results](benchmark/benchmark_results.md) · [unseen pairs](benchmark/fresh_results.md) · [extraction results](benchmark/extraction_results.csv). Cashfree was not run: its free web tool hit a daily limit and full access needs merchant KYC.

## AWS

API Gateway (HTTP API, throttled) → Lambda container (Python, Tesseract OCR, rule engine) → DynamoDB (verdicts only, 1-hour TTL). A second small Lambda serves the web app from the same HTTPS address, because CloudFront wasn't available on our free-plan account. CloudWatch keeps 7 days of logs with no document content and an alarm on errors. Everything is one SAM stack in `ap-southeast-2`.

## Team

| Person | Role |
| --- | --- |
| Bhavishya Puri | AWS, backend pipeline, OCR, deployment, frontend v2 |
| Arjav Jain | Name and date-of-birth engine |
| Khushi Nirwan | Frontend: upload and checking screens |
| Adya Mohanka | Evidence: benchmark pairs, live tests, survey, Hindi review |

## How it works

1. **OCR reads.** Tesseract (English and Hindi) runs inside the Lambda container and returns every line exactly as printed, with confidence scores. Layout rules pick out the name and date of birth for each document type. Low-confidence fields are flagged, not guessed.
2. **Rules decide.** Deterministic Python code produces the portal view and the person view.
3. **Rules explain.** Reviewed Hindi and English sentence templates turn verdicts into a fix plan; the phone's built-in voice reads it aloud.

No AI model makes or words any verdict. (Bedrock and Textract are locked on the AWS free plan; the design does not need them.)

Photos are processed in memory and never stored. Only the verdict is kept, for one hour, in DynamoDB.

## Repository layout

| Folder | What lives there | Owner |
| --- | --- | --- |
| `docs/contract.md` | The API request and response everyone codes against | Everyone |
| `backend/src/ek_naam/` | Lambda handler, extraction, explanation, storage | Workstream 1 |
| `backend/src/ek_naam/engine/` | Portal view, person view, fix direction | Workstream 2 |
| `frontend/` | Mobile web app (React + Vite) | Workstream 3 |
| `benchmark/` | Name pairs and the scoring script | Workstreams 2 and 4 |
| `synthetic-docs/` | Invented test documents only | Workstream 4 |
| `infra/` | AWS SAM template, region `ap-southeast-2` (Sydney; the free plan is limited to one region) | Workstream 1 |

## Run it locally

Backend tests:

```
cd backend
pip install -e ".[dev]"
python -m pytest -q
```

Frontend:

```
cd frontend
cp .env.example .env
npm install
npm run dev
```

Benchmark:

```
python3 benchmark/run.py
```

Deploy (Workstream 1, needs AWS SAM CLI and credentials):

```
cd frontend && npm ci && npm run build
cd ../infra
sam build
sam deploy
```

`npm run build` writes the site into `site/static`. The stack serves the site and the API from the same address: `SiteUrl` is the app, `ApiUrl` is the checker.

## Team rules

- Work on a branch named after your workstream, for example `ws2-engine`, and open a pull request into `main`. CI must pass.
- Never commit real documents, real names, `.env` files or AWS keys.
- Never log names, dates of birth, Aadhaar digits or images.
- If you need to change `docs/contract.md`, tell the team first.

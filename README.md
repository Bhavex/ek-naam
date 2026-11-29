# Ek Naam

**See what the scholarship portal sees, before you submit.**

Ek Naam reads the name and date of birth on a student's Aadhaar, 12th marksheet and bank passbook, and shows two verdicts for every difference: what a strict portal check will do (portal view), and whether it is still the same person (person view). It then explains which document to correct, using the scheme's official FAQ where one exists, in Hindi or English, read aloud.

Built for the Campus to Cloud Hackathon (AWS, Techfest IIT Bombay). First target: NSP One-Time Registration and the PM-USP Central Sector Scholarship.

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
pip install pytest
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

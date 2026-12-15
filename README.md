# Security Compliance Scanner
> Evaluates a host's security configuration against baseline controls and reports a weighted score, **how much of the baseline was actually checked**, and a fix for every failed control.
Demo: [TODO: add a link]
<!-- TODO: dashboard screenshot here -->

Dashboard

## Features
 
- Submit a host configuration as JSON and get a weighted compliance score
- **Coverage reporting:** a score based on 1 of 5 rules is flagged, not presented as "compliant"
- Every failed control returns its severity and a concrete remediation
- Strict input validation: typos and wrong types are rejected, not ignored
- Scan history stored in SQLite, viewable from the dashboard
 
> [!NOTE]
> This tool evaluates the configuration you submit. It does not scan live hosts, collect settings automatically, or detect vulnerabilities.

## Quick start
 
```bash
# TODO: confirm once docker-compose.yml exists
docker compose up --build
```
 
Open http://localhost:5173.
 
<details>
<summary>Run without Docker</summary>
 
Backend:
 
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload        # http://localhost:8000 (interactive docs at /docs)
```
 
Frontend:
 
```bash
cd frontend
npm install
npm run dev                      # http://localhost:5173
```
 
Tests:
 
```bash
python -m pytest -v
```
 
</details>
 
 ## How it works
 
**Score and coverage are reported together.** The score is the weighted share of *evaluated* rules that passed (HIGH = 5, MEDIUM = 3, LOW = 1). Coverage is how many rules had data to evaluate. A score of 100 with 1/5 coverage means very little, so the UI shows them side by side and warns when coverage is incomplete.
 
**Missing data is `UNKNOWN`, never a silent pass.** If a field isn't supplied, that rule isn't evaluated. If nothing can be evaluated, the score is `null` ("Not scored") rather than a misleading 0 or 100.
 
**Unknown fields and wrong types are rejected** (`extra="forbid"`, `strict=True`). A typo like `ntp_enable` returns a 422 instead of being ignored, so nobody can believe a check passed when it never ran.

**Reproducible history.** Each scan stores the ruleset version and the submitted input, so an old score can be explained after the rules change.

### Rules
 
| ID | Control | Severity |
|----|---------|----------|
| SSH-001 | SSH root login is disabled | HIGH |
| FW-001 | Firewall is enabled | HIGH |
| PWD-001 | Minimum password length is at least 14 characters | MEDIUM |
| AUD-001 | Audit logging is enabled | TODO |
| NTP-001 | Time synchronization (NTP) is enabled | TODO |

## Screenshots

| Low coverage warning | Findings with remediation |
|---|---|
 
**Input validation:**
 
| Unknown field | Wrong type | Malformed JSON |
|---|---|---|
| `nt_enabled: Extra inputs are not permitted` | `password_min_length: Input should be a valid integer` | `Invalid JSON: Expected ',' or '}'...` |

## API
 
| Method | Path | Description |
|--------|------|-------------|
| POST | `/scan` | Evaluate a configuration, save the scan, return its ID |
| GET | `/scans` | List past scans (summary fields only) |
| GET | `/scan/{id}` | One scan with its findings (404 if not found) |
 
<details>
<summary>Example request and response</summary>
 
Request body for `POST /scan`:
 
```json
{
  "ssh_root_login": true,
  "password_min_length": 6,
  "firewall_enabled": false,
  "audit_logging_enabled": true,
  "ntp_enabled": true
}
```
 
Response from `GET /scan/12`:
 
```json
{
  "id": 12,
  "score": 24,
  "rules_evaluated": 5,
  "rules_total": 5,
  "findings": [
    { "id": "SSH-001", "severity": "HIGH", "remediation": "Disable root login via SSH." },
    { "id": "FW-001", "severity": "HIGH", "remediation": "Enable the firewall." },
    { "id": "PWD-001", "severity": "MEDIUM", "remediation": "Set the minimum password length to at least 14 characters." }
  ],
  "created_at": "2026-12-15T16:03:49.873787"
}
```
  
</details>
 
## Security considerations
 
- Submitted configuration is treated as untrusted input and validated against a strict schema
- The frontend renders results through React's default escaping (no `dangerouslySetInnerHTML`)
- CORS is limited to the local frontend origin <!-- TODO: confirm after tightening: no credentials, GET and POST only -->
- No secrets are stored or required; database and environment files are git-ignored
 
> [!WARNING]
> There is no authentication or rate limiting. Run it locally or behind your own access controls.
 
## Known limitations and future work
 
- **Test isolation:** tests currently run against the same SQLite file as the app. Planned: override the database dependency in tests with an isolated temporary database.
- Evaluates supplied configuration only. A collector script that reads real host settings is a natural next step.
- Authentication and rate limiting for any shared deployment.
- Optional `/explain` endpoint using an LLM to explain findings in plain language; pass/fail decisions would stay rule-based.
- Database migrations (the schema is currently recreated by deleting the SQLite file).
 
<details>
<summary>Project structure</summary>
 
```
.
├── main.py            # FastAPI routes and CORS
├── models.py          # HostConfig request validation
├── rules.py           # Rule definitions and evaluate()
├── scanner.py         # Scoring and coverage
├── database.py        # SQLAlchemy setup
├── db_models.py       # Scan table
├── test_api.py        # API tests
└── frontend/          # React (Vite) dashboard
```
 
</details>
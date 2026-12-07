# job-feed-starter (practice repo for a hiring task)

**[Live Demo](https://shilwantharshal.github.io/beep-backend-assessment/)**: https://shilwantharshal.github.io/beep-backend-assessment/

GitHub Pages hosts only the static frontend, which reads `data/jobs.json` directly.
The Python API (`GET /jobs`) is not deployed; run it locally as described under [Backend API](#backend-api).

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
served by a small HTTP API and a static mobile-first page. See `ISSUE.md` for the task and `NOTES.md` for what changed.

```
data/jobs.json          source data
jobfeed/feed.py         cleaning, fresher filter, search()
jobfeed/server.py       GET /jobs endpoint (standard library only)
index.html, web/        static frontend (vanilla HTML/CSS/JS)
tests/                  backend, API and frontend-parity tests
```

## Setup and tests

Requires Python 3.8+. The app uses only the standard library; the tests need pytest 7 or newer.

```
pip install "pytest>=7"
pytest -q
```

`tests/test_frontend_parity.py` runs `web/feed.js` with Node.js to check it matches the Python logic.
It is skipped if `node` is not installed.

## Backend API

```
python -m jobfeed.server              # http://127.0.0.1:8000
python -m jobfeed.server --host 0.0.0.0 --port 8080
```

`GET /jobs?city=Pune&q=analyst` returns a JSON array of fresher posts, newest first.

| Parameter | Meaning |
|---|---|
| `city` | Optional. Case-insensitive; aliases match, so `bangalore` finds Bengaluru. |
| `q` | Optional. Case-insensitive substring of the job title. |

Both parameters are optional; a blank value means no filter.

| Status | When |
|---|---|
| `200` | Success. An empty array means no matches. |
| `400` | A parameter was given more than once. |
| `404` | Unknown path. |
| `405` | Method other than GET. |
| `500` | Unexpected server error. Details are logged, not returned. |

In Python: `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py`.

## Frontend

The page reads `data/jobs.json` directly and needs no backend. Choose a city or type a role to filter.
Browsers block module scripts and `fetch` over `file://`, so serve the repo root over HTTP:

```
python -m http.server 8080            # then open http://127.0.0.1:8080/
```

## Deployment (static)

All paths are relative, so the site works at a domain root or under a sub-path. There is no build step.

- **GitHub Pages:** go to Settings, then Pages, then Deploy from a branch. Pick `main` and `/ (root)`.
- **Vercel:** import the Git repository with Framework Preset "Other", no build command, and the repo root as the output.

Deploy from Git rather than a local folder upload, so that git-ignored local files are not published.

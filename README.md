# RepoLens: Automated Static Code Quality & Complexity Analyzer

**Course:** Software Engineering Graduation Project (2026–2027)  
**Department:** Software Engineering, Altınbaş University  
**Instructor:** Dr. F. Kuzey Edes Huyal  
**Student:** Mohammed Alnajjar  
**Repository:** https://github.com/Mohammad-Alnajjar4/repolens

RepoLens is a web application that analyses Python code, pasted in directly or fetched
from a public GitHub URL. It reports the **cyclomatic complexity of every function**,
detects **hardcoded credentials**, and keeps a **history of scans** in SQLite.

---

## Project Overview

RepoLens has a FastAPI backend, an analysis engine built on Python's own `ast`
parser, and a lightweight browser dashboard. Code is **parsed, never executed**, so it is
safe to analyse untrusted snippets. Each analysis returns per-function complexity scores
with a Low / Moderate / High rating, file-level metrics, and line-numbered security
warnings.

## Problem

- Functions with many branches are hard to understand, test and maintain. McCabe's
  cyclomatic complexity is a well-known measure of this, but students and junior
  developers rarely check it.
- Developers regularly commit API keys and passwords into public repositories by
  accident. Large-scale studies show this happens thousands of times a day on GitHub
  (Meli et al., NDSS 2019).
- Existing tools (`radon`, `pylint`, secret scanners) are command-line tools aimed at
  experienced users and do not show a simple visual overview of a snippet or a GitHub link.

## Objectives

1. Compute McCabe cyclomatic complexity for every Python function, without executing the code.
2. Detect likely hardcoded credentials while keeping false positives low.
3. Analyse code from a pasted snippet **or** directly from a public GitHub URL.
4. Persist scan summaries so users can compare results over time.
5. Present everything in a simple web dashboard and a documented REST API.
6. Build the system with a clean, modular, tested and reproducible architecture.

## Main Features

- 🔢 **Per-function cyclomatic complexity** with Low (≤5) / Moderate (6–10) / High (>10) ratings
- 📏 **File metrics**: lines of code (excluding blanks and comments), function count, average and max complexity
- 🔐 **Hardcoded secret detection** for variables such as `API_KEY`, `password`, `access_token`, ignoring placeholders like `changeme`
- 🐙 **GitHub integration**: analyse a repository directory or a single `.py` file by URL (with optional token)
- 🗄️ **Scan history** stored in SQLite, with delete support
- ⚠️ **Clear error handling**: empty input, syntax errors (with line number), invalid URLs, 404, rate limits, network failures
- 🔍 **Annotated source view**: each function's complexity is shown next to its definition, and lines with hardcoded credentials are highlighted
- 🌗 **Light and dark themes**: follows your system setting and remembers your choice
- 📖 **Interactive API docs** generated automatically at `/docs`

## Architecture

```mermaid
flowchart LR
    UI["Browser dashboard<br/>static/index.html"] -- "HTTP / JSON" --> API["FastAPI<br/>src/main.py"]
    API --> AN["Analyzer<br/>src/analyzer.py"]
    API --> GC["GitHub client<br/>src/github_client.py"]
    API --> DB["Persistence<br/>src/database.py"]
    GC -- HTTPS --> GH["GitHub REST API"]
    DB --> SQL[("SQLite")]
```

The analyzer has no I/O and doesn't know where code comes from, so it can be tested in
isolation. The full design is in **[docs/architecture.md](docs/architecture.md)**. It
covers the component, sequence, ER and deployment diagrams, the technology decisions,
and how the plan compares with what was built.

## Technology Stack

| Layer | Technology | Why |
|---|---|---|
| Language | Python 3.11+ | Same language as the code being analysed; `ast` is built in |
| Analysis | `ast` (standard library) | Exact Python grammar, no code execution, no extra dependency |
| Web framework | FastAPI + Uvicorn | Pydantic validation, automatic OpenAPI docs, built-in test client |
| HTTP client | httpx | Clean timeouts, used by FastAPI's `TestClient` |
| Database | SQLite (`sqlite3`) | Zero installation, file-based, parameterised queries |
| Frontend | HTML + vanilla JavaScript | No build step needed |
| Testing | pytest | Fixtures for temporary databases and mocking |

## Installation

**Requirements:** Python 3.11 or newer (tested with 3.13 and 3.15) and Git. No database
server is needed.

```bash
git clone https://github.com/Mohammad-Alnajjar4/repolens.git
cd repolens
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

All settings are optional and are read from environment variables (see `src/config.py`).
`.env.example` lists every variable with its default. The app doesn't load `.env` files by
itself, so set the variables in your terminal before starting it, as shown below.
**Never commit real tokens.** `.env` is already in `.gitignore`.

| Variable | Default | Description |
|---|---|---|
| `GITHUB_TOKEN` | *(empty)* | GitHub personal access token. Raises the API limit from 60 to 5,000 requests/hour. Read-only public access is enough. |
| `REPOLENS_DB_PATH` | `./repolens.db` | Location of the SQLite database file |
| `MAX_REPO_FILES` | `10` | Maximum number of `.py` files downloaded per GitHub request |
| `REQUEST_TIMEOUT_SECONDS` | `10.0` | Timeout for each GitHub HTTP request |

Example:

```bash
# Windows (PowerShell)
$env:GITHUB_TOKEN = "ghp_your_token_here"
# macOS / Linux
export GITHUB_TOKEN="ghp_your_token_here"
```

## Running the Project

```bash
uvicorn src.main:app --reload
```

Then open:

- Dashboard: <http://127.0.0.1:8000/>
- Interactive API docs: <http://127.0.0.1:8000/docs>

The database file and table are created automatically on first start.

## Running Tests

```bash
pytest -v
```

The tests use a temporary database and a mocked GitHub API, so they need no network access
and don't touch your real `repolens.db`.

| ID | What it verifies | Requirement |
|---|---|---|
| T01 | Complexity of a function with `if`, `and`, `for` = 4 | FR-04 |
| T02 | `API_KEY = "sk-..."` flagged; `"Enter password"` label not flagged | FR-07, FR-08 |
| T03 | Snippet is analysed, saved, then deleted through the API | FR-01, FR-12, FR-14 |
| T04 | Whitespace-only input and syntax errors return HTTP 422 | FR-02, FR-03 |
| T05 | GitHub URL parsing and the GitHub endpoint (mocked) | FR-09, FR-10 |
| T06 | 1,000-line file analysed in under 1.5 s | NFR-01 |
| T07 | API writes to the test database, not the real one (regression test) | NFR-10 |
| T08 | GitHub 404 / 403 / network errors become clear messages and the right HTTP status | FR-11 |
| T09 | GitHub folders: only `.py` files, at most `MAX_REPO_FILES`; non-Python file rejected | FR-09, NFR-07 |
| T10 | Scan history is newest first | FR-13 |
| T11 | Deleting a scan that doesn't exist returns 404 | FR-14 |
| T12 | Accepted and rejected GitHub URL forms | FR-10 |
| T13 | A nested function doesn't inflate its parent's complexity | FR-04 |
| T14 | Placeholder and short values are not flagged as secrets | FR-08 |
| T15 | The dashboard page is served | FR-15 |

The testing strategy, the full test table with expected and actual results, the manual
dashboard checks and the failure log are in **[docs/testing.md](docs/testing.md)**. Test
output is saved in `evidence/`.

## Usage

### Dashboard

`examples/demo_shop.py` is a ready-made demo file. It has low, moderate and high complexity
functions, two real hardcoded credentials, and three values that look similar but are not
flagged (an environment variable, a placeholder and a label).

1. **Analyze a snippet:** on the **Paste code** tab, enter a file name, paste Python code and click **Analyze code**.
   The result shows the code with each function's complexity next to it, a table of functions
   sorted by complexity, and any security warnings. Press **Ctrl + Enter** to analyse from the code box.
2. **Analyze GitHub:** open the **GitHub link** tab, paste a URL such as
   `https://github.com/psf/requests/blob/main/src/requests/models.py` or a repository /
   directory URL, then click **Analyze from GitHub**. When several files are analysed, click a
   file name to switch between their reports.
3. **History:** every scan appears in the *Scan history* table. Click **Delete** to remove one.

### REST API

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"filename": "demo.py", "source_code": "def f(x):\n    if x > 0 and x < 10:\n        return 1\n    return 0\n"}'
```

Example response (abridged):

```json
{
  "scan_id": 1,
  "filename": "demo.py",
  "total_loc": 4,
  "function_count": 1,
  "average_complexity": 3.0,
  "max_complexity": 3,
  "functions": [{"name": "f", "lineno": 1, "complexity": 3, "rating": "Low (Simple)"}],
  "warnings": []
}
```

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/analyze` | Analyse a code snippet |
| `POST` | `/api/analyze-github` | Analyse Python files from a GitHub URL |
| `GET` | `/api/scans` | List the 20 most recent scans |
| `DELETE` | `/api/scans/{id}` | Delete a scan |

## Screenshots / Demo

**Analysis result.** `examples/demo_shop.py` analysed: each function's complexity is shown next to its
definition, and the two hardcoded credentials are highlighted.

![Analysis result for demo_shop.py](docs/screenshots/analysis-result.png)

| Dark mode | GitHub analysis |
|---|---|
| ![Dashboard in dark mode](docs/screenshots/dashboard-dark.png) | ![Analysis of a file fetched from GitHub](docs/screenshots/github-analysis.png) |

| Interactive API documentation (`/docs`) | Test suite: 27 passed |
|---|---|
| ![FastAPI interactive API docs](docs/screenshots/api-docs.png) | ![pytest output showing 27 passed](docs/screenshots/tests-passing.png) |

## Repository Structure

```
repolens/
├── src/
│   ├── main.py            # FastAPI app and REST routes
│   ├── analyzer.py        # Complexity + secret detection (ast-based)
│   ├── github_client.py   # GitHub URL parsing and file download
│   ├── database.py        # SQLite persistence
│   └── config.py          # Environment-based configuration
├── static/
│   └── index.html         # Browser dashboard
├── tests/
│   ├── conftest.py            # shared fixture: test client + temporary database
│   ├── test_repolens.py       # T01–T07
│   └── test_api_and_github.py # T08–T15
├── docs/
│   ├── screenshots/           # Screenshots used in this README
│   ├── requirements.md        # FR / NFR / constraints / user stories
│   ├── architecture.md        # Diagrams and design decisions
│   ├── development-stages.md  # Development stage records
│   ├── testing.md             # Test strategy, test cases and results
│   ├── progress-log.md        # Weekly progress log
│   └── references.md          # Academic and technical references
├── examples/
│   └── demo_shop.py       # Demo file for the dashboard
├── evidence/              # Test outputs and screenshots per week
├── requirements.txt
├── .env.example           # Documented configuration variables
├── pytest.ini
└── README.md
```

## Known Limitations

- Only **Python** code is supported.
- Complexity counting does not yet handle `match`/`case`, `assert` or comprehensions,
  so scores can be lower than Radon's for code that uses them. Like Radon, `with` blocks
  count +1, which differs from McCabe's original definition.
- Secret detection only checks plain `name = "literal"` assignments. It misses annotated
  assignments (`password: str = "..."`), attributes (`self.api_key = "..."`), dictionary
  values and default arguments.
- GitHub analysis does not recurse into sub-directories and analyses at most 10 files.
- Only public repositories are supported. Without a token, GitHub allows 60 requests/hour.
- There is no authentication, so it is intended for local or trusted use.

## Future Improvements

- Count `match`/`case`, `assert` and comprehensions, and cross-validate scores against `radon`.
- Broaden secret detection (annotated assignments, attributes, dict literals) and add
  entropy-based detection of random-looking keys.
- Recursive GitHub traversal and a multi-file summary view.
- Dockerfile and GitHub Actions CI that runs the test suite on every push.
- Support for additional languages.

## Authors

**Mohammed Alnajjar** — Software Engineering, Altınbaş University
Supervisor: Dr. F. Kuzey Edes Huyal

## References

The full list is in **[docs/references.md](docs/references.md)**. Key sources:

- T. J. McCabe, "A Complexity Measure," *IEEE Transactions on Software Engineering*, 1976.
- M. Meli, M. R. McNiece, B. Reaves, "How Bad Can It Git? Characterizing Secret Leakage in Public GitHub Repositories," *NDSS*, 2019.
- Python `ast` documentation — <https://docs.python.org/3/library/ast.html>
- FastAPI documentation — <https://fastapi.tiangolo.com/>


**Live demo:** https://repolens-xxxx.onrender.com (free hosting: the first visit after a quiet period can take up to a minute to load)

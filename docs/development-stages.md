# Development Stage Records

The roadmap (Section 16) requires at least five documented development stages.

> **Note on commit evidence for Stages 1–3:** the code for Stages 1–3 was developed
> locally and pushed to GitHub in a single commit (`b47ac5f`, 25 Nov 2026), not stage by
> stage. Each record below therefore points to the files and functions that make up the
> stage within that commit. From Stage 4 onward, every stage is linked to its own commits.

> ✏️ **To complete before submission:** fill in each `TODO` with the real date you did the
> work and add the screenshot to `docs/screenshots/`.

---

## Stage 1 — First Working Prototype: Complexity Analyzer

| Field | Record |
|---|---|
| **Date** | TODO (Week 4) |
| **Objective** | Show that Python's `ast` module can measure the cyclomatic complexity of each function without running the code. |
| **Implemented functionality** | `analyze_python_code()` in `src/analyzer.py`: parses source with `ast.parse`, finds every `FunctionDef`/`AsyncFunctionDef`, counts decision points (`if`, `for`, `while`, `except`, `with`, ternary, `and`/`or`), rates each function Low / Moderate / High, and computes lines of code, average and maximum complexity. |
| **Technical decision** | Use the standard-library `ast` instead of `radon`, to implement the metric myself and avoid executing user code (NFR-03). Use a `NodeVisitor` subclass with one counter per function. |
| **Problem encountered** | Walking the whole tree with `ast.walk` made an outer function's score include the branches of any function defined *inside* it, so nested helpers inflated their parent's complexity. |
| **Solution** | The visitor (`_SingleFunctionComplexityVisitor`) overrides `visit_FunctionDef` / `visit_AsyncFunctionDef` to `return` without visiting children. Each function's body is visited separately, and inner functions are reported on their own. |
| **Problem encountered (2)** | Invalid Python raised a raw `SyntaxError`, which would crash any caller. |
| **Solution (2)** | `SyntaxError` is caught and re-raised as `ValueError` with the line number (`"Python SyntaxError at line N: …"`). Empty or whitespace-only input is rejected up front. |
| **Related GitHub commit** | `b47ac5f` — `src/analyzer.py` |
| **Evidence** | Test T01 (complexity = 4 for `if` + `and` + `for`), test T04 (syntax error → 422). Screenshot: TODO `docs/screenshots/stage1-analyzer.png` (terminal output of analysing a sample file). |
| **Next step** | Detect hardcoded secrets, persist results, and expose the analyzer over a REST API. |

---

## Stage 2 — Initial Core Functionality: Secret Detection, Persistence and REST API

| Field | Record |
|---|---|
| **Date** | TODO (Week 5) |
| **Objective** | Turn the analyzer into a usable service: flag hardcoded credentials, store scan results, and make everything available over HTTP. |
| **Implemented functionality** | • Secret detection in `analyzer.py` (`SENSITIVE_VAR_PATTERN`, `SAFE_PLACEHOLDERS`).<br>• `src/database.py`: `scans` table, `init_db`, `save_scan`, `list_scans`, `delete_scan`.<br>• `src/main.py`: FastAPI app with `POST /api/analyze`, `GET /api/scans`, `DELETE /api/scans/{id}`, Pydantic request models, DB created on start-up via `lifespan`.<br>• `src/config.py`: settings from environment variables. |
| **Technical decision** | Store only **summary metrics**, not source code, so the database never holds code that may itself contain secrets. SQLite with parameterised queries (NFR-05). Map `ValueError` → HTTP 422 so bad input never causes a 500. |
| **Problem encountered** | A naive search for words like "password" in string literals produced false positives, e.g. `USER_LABEL = "Enter password"`. |
| **Solution** | Check the **variable name** rather than the value, require the value to be at least 6 characters, and ignore known placeholders (`changeme`, `your_api_key`, …). |
| **Related GitHub commit** | `b47ac5f` — `src/analyzer.py`, `src/database.py`, `src/main.py`, `src/config.py` |
| **Evidence** | Test T02 (`API_KEY` flagged, `USER_LABEL` not flagged), test T03 (analyse → save → delete through the API). Screenshot: TODO `docs/screenshots/stage2-api-docs.png` (FastAPI `/docs` page or a `curl` response). |
| **Next step** | Analyse code directly from GitHub and build a browser dashboard. |

---

## Stage 3 — Main System Development: GitHub Integration and Dashboard

| Field | Record |
|---|---|
| **Date** | TODO (Week 5) |
| **Objective** | Let users analyse public GitHub code by URL and use the whole system from a browser. |
| **Implemented functionality** | • `src/github_client.py`: `parse_github_url()` (repo, directory or `blob/<branch>/<path>` URLs), `fetch_python_files_from_github()` using the GitHub Contents API and `httpx`.<br>• `POST /api/analyze-github` endpoint.<br>• `static/index.html`: dashboard with snippet analysis, GitHub analysis, results table, warnings and scan history with delete. |
| **Technical decision** | Keep GitHub access in its own module so the analyzer stays free of network code (see `docs/architecture.md`, Section 9). Translate GitHub failures into specific exceptions (`LookupError`, `PermissionError`, `ConnectionError`) and then into HTTP 404 / 403 / 502 in the API layer. |
| **Problem encountered** | Unauthenticated GitHub API calls are limited to 60 per hour, and each file download is a separate request, so a large repository could use up the limit in one scan. |
| **Solution** | Limit downloads to `MAX_REPO_FILES` (default 10), support an optional `GITHUB_TOKEN` (5,000 requests/hour), and return a clear 403 message when the limit is reached. A configurable request timeout prevents the server from hanging. |
| **Related GitHub commit** | `b47ac5f` — `src/github_client.py`, `src/main.py`, `static/index.html` |
| **Evidence** | Test T05 (URL parser and mocked GitHub endpoint). Screenshot: TODO `docs/screenshots/stage3-dashboard.png` (dashboard after analysing a GitHub URL). |
| **Known gaps found** | Sub-directories are not traversed, and only the first file's report is shown in the dashboard (FR-16, FR-17). |
| **Next step** | Systematic testing (Week 6): fix defects found by testing and document them (Stage 4). |

---

## Stage 4 — Testing and Correction *(Week 6, in progress)*

| Field | Record |
|---|---|
| **Date** | 7 Dec 2026 |
| **Objective** | Make the automated test suite trustworthy and isolated from the developer's data (NFR-10). |
| **Problem encountered** | After `pytest` ran, a `repolens.db` file appeared in the project root, so the tests were writing to the real database even though the fixture patched `src.database.DB_PATH` to a temporary file. |
| **Diagnosis** | `database.py` declared `def save_scan(..., db_path: str = DB_PATH)`. Python evaluates default arguments **once, when the function is defined**, so the original path was fixed at import time and the fixture's `monkeypatch` had no effect. `init_db()` in the FastAPI `lifespan` had the same problem. |
| **Correction** | Default `db_path` changed to `None`, and the module-level `DB_PATH` is now read when the function is **called** (`_resolve_path()`). |
| **Test** | New regression test T07 patches `DB_PATH`, calls the API, and asserts that rows are written to the temporary database and that the default database file is not created. It **failed before** the fix and **passes after** it. |
| **Related GitHub commits / issue** | Issue: *Tests write to the real repolens.db*; branch `fix/test-db-isolation` (see that branch's commits). |
| **Evidence** | `evidence/week-06/pytest-results-after-db-fix.txt` |
| **Next step** | Further tests for GitHub error paths (404 / 403 / network), `GET /api/scans`, and deleting a scan ID that doesn't exist. |

---

## Stage 5 — Final Integrated System *(Week 7, planned)*

| Field | Record |
|---|---|
| **Date** | |
| **Objective** | |
| **Implemented functionality** | |
| **Technical decision** | |
| **Problem encountered** | |
| **Solution** | |
| **Related GitHub commit** | |
| **Evidence** | |
| **Next step** | |

# RepoLens — Architecture and Technical Design

**Roadmap phase:** Week 3 — Architecture and Technical Design (updated Week 5)

The diagrams below are written in [Mermaid](https://mermaid.js.org/), which GitHub
renders automatically. Their source is kept in this file so the diagrams stay in
version control and can be updated together with the code.

---

## 1. Architectural Style

RepoLens is a **layered monolith**: a single FastAPI process that serves both a static
HTML dashboard and a JSON REST API. Each layer has one responsibility and only depends
on the layers below it.

| Layer | Module | Responsibility |
|---|---|---|
| Presentation | `static/index.html` | Browser dashboard; calls the REST API with `fetch()` |
| API / controller | `src/main.py` | HTTP routes, request validation (Pydantic), mapping exceptions to HTTP status codes |
| Domain / analysis | `src/analyzer.py` | Parses Python with `ast`, computes complexity, detects hardcoded secrets. No I/O. |
| Integration | `src/github_client.py` | Parses GitHub URLs, calls the GitHub REST API, downloads raw files |
| Persistence | `src/database.py` | SQLite schema creation, insert / list / delete scan summaries |
| Configuration | `src/config.py` | Reads settings from environment variables with safe defaults |

## 2. Component Diagram (Figure 1)

```mermaid
flowchart TB
    subgraph Browser
        UI["Dashboard<br/>static/index.html"]
    end

    subgraph Server["FastAPI application (uvicorn)"]
        API["API layer<br/>src/main.py"]
        AN["Analyzer<br/>src/analyzer.py<br/>(ast-based)"]
        GC["GitHub client<br/>src/github_client.py<br/>(httpx)"]
        DB["Persistence<br/>src/database.py"]
        CFG["Config<br/>src/config.py"]
    end

    SQL[("SQLite<br/>repolens.db")]
    GH["GitHub REST API<br/>api.github.com +<br/>raw.githubusercontent.com"]

    UI -- "HTTP / JSON" --> API
    API --> AN
    API --> GC
    API --> DB
    GC -- "HTTPS GET" --> GH
    DB --> SQL
    CFG -. settings .-> GC
    CFG -. settings .-> DB
```

*Figure 1 — Main components of RepoLens and their dependencies. Solid arrows are calls;
dotted arrows are configuration values read at start-up.*

Key point: **the analyzer does not know where code comes from.** Both the snippet route
and the GitHub route pass a plain string into `analyze_python_code()`. This keeps the
core logic testable without a network or a database (tests T01, T02, T06).

## 3. REST API

| Method | Path | Request body | Success | Errors |
|---|---|---|---|---|
| `GET` | `/` | — | Dashboard HTML | — |
| `POST` | `/api/analyze` | `{filename, source_code}` | `200` report + `scan_id` | `422` empty / syntax error |
| `POST` | `/api/analyze-github` | `{repo_url}` | `200` `{analyzed_files, reports[]}` | `422` bad URL / no `.py`, `404` not found, `403` rate limit, `502` network |
| `GET` | `/api/scans` | — | `200` `{scans[]}` (newest 20) | — |
| `DELETE` | `/api/scans/{id}` | — | `200` `{deleted, scan_id}` | `404` unknown ID |

FastAPI also generates interactive documentation at `/docs`.

## 4. Sequence Diagram — Analyze a GitHub Repository (Figure 2)

```mermaid
sequenceDiagram
    actor U as User
    participant UI as Dashboard
    participant API as main.py
    participant GC as github_client.py
    participant GH as GitHub API
    participant AN as analyzer.py
    participant DB as database.py

    U->>UI: Paste GitHub URL, click "Fetch & Analyze"
    UI->>API: POST /api/analyze-github {repo_url}
    API->>GC: fetch_python_files_from_github(url)
    GC->>GC: parse_github_url() → owner, repo, branch, path
    GC->>GH: GET /repos/{owner}/{repo}/contents/{path}?ref=branch
    alt 404 / 403 / network error
        GH-->>GC: error
        GC-->>API: LookupError / PermissionError / ConnectionError
        API-->>UI: 404 / 403 / 502 + message
    else success
        GH-->>GC: file or directory listing
        loop each .py file (max MAX_REPO_FILES)
            GC->>GH: GET download_url
            GH-->>GC: raw source
        end
        GC-->>API: [{filename, source_code}]
        loop each file
            API->>AN: analyze_python_code(source, filename)
            AN-->>API: report
            API->>DB: save_scan(report, "github")
            DB-->>API: scan_id
        end
        API-->>UI: 200 {analyzed_files, reports}
        UI-->>U: Show report + refresh history
    end
```

*Figure 2 — Interaction between components when a user analyses a GitHub URL.*

## 5. Data Model (Figure 3)

```mermaid
erDiagram
    SCANS {
        INTEGER id PK "AUTOINCREMENT"
        TEXT filename "NOT NULL"
        TEXT source_type "NOT NULL: 'snippet' | 'github'"
        INTEGER total_loc "NOT NULL"
        INTEGER function_count "NOT NULL"
        REAL average_complexity "NOT NULL"
        INTEGER max_complexity "NOT NULL"
        INTEGER warning_count "NOT NULL"
        TEXT created_at "NOT NULL, ISO-8601 UTC"
    }
```

*Figure 3 — The single `scans` table.* Only **summary metrics** are stored, not the
submitted source code. This was a deliberate decision: it keeps the database small and
avoids storing code that may itself contain secrets (see FR-07).

## 6. Analysis Algorithm

### 6.1 Cyclomatic complexity

Based on McCabe (1976): complexity = number of decision points + 1.
For each `FunctionDef` / `AsyncFunctionDef` found by `ast.walk`, a visitor walks the
function **body** and adds:

| AST node | +1 per | Rationale |
|---|---|---|
| `If`, `IfExp` | branch | conditional |
| `For`, `AsyncFor`, `While` | loop | loop condition |
| `ExceptHandler` | handler | alternative path |
| `BoolOp` (`and`/`or`) | operand − 1 | short-circuit branches |
| `With` | statement | follows Radon's convention [16]: a context manager may suppress exceptions, like `try/except` |

Nested function definitions are **not** entered by the visitor, so an inner function
does not inflate its parent's score; `ast.walk` reports the inner function separately.

> **Design choice:** McCabe's original definition [1] does not treat `with` as a decision
> point, but Radon [16], the most widely used Python complexity tool, adds +1 for it.
> RepoLens follows Radon so that its scores can be cross-checked against Radon.
>
> **Known gaps (to fix):** `match`/`case` branches, `assert`, and comprehensions are not yet
> counted, although Radon counts all three. As a result, RepoLens can report lower
> scores than Radon for code that uses them.

### 6.2 Hardcoded secret detection

A warning is produced when **all** of these hold:
1. the statement is a plain assignment `name = "string literal"`;
2. the variable name matches `api_key|secret|password|passwd|pwd|auth_token|access_token|private_key` (case-insensitive);
3. the stripped value is at least 6 characters long;
4. the value is not a known placeholder (`changeme`, `placeholder`, …).

Rule 2 avoids false positives such as `label = "Enter password"` (test T02).

## 7. Technology Decisions

| Decision | Alternatives considered | Reason for choice |
|---|---|---|
| **Python 3** | Java, JavaScript | The analysed language is Python, so the standard library's `ast` parser can be used directly with an exact grammar. |
| **`ast` (standard library)** for analysis | `radon`, `lizard`, `pylint` | Implementing the metric myself demonstrates understanding of the algorithm; no extra dependency; parsing never executes user code (NFR-03). Radon can be used later to cross-validate results. |
| **FastAPI** | Flask, Django | Automatic request validation with Pydantic, automatic OpenAPI docs at `/docs`, built-in `TestClient` for integration tests. Django is too heavy for one table. |
| **SQLite** | PostgreSQL, MySQL | Zero-installation, file-based, included in Python; enough for a single-user tool (C-05). Parameterised queries prevent SQL injection (NFR-05). |
| **httpx** | `requests`, `urllib` | Supports timeouts cleanly, is the client used by FastAPI's `TestClient`, and offers an async API if needed later. |
| **Plain HTML + JavaScript** dashboard | React, Vue | No build step; the dashboard is small; keeps the project focused on the analysis engine. |
| **Environment variables** for configuration | Config file in repo | Keeps `GITHUB_TOKEN` out of version control (NFR-04). |
| **pytest** | `unittest` | Fixtures (`tmp_path`, `monkeypatch`) make it easy to isolate the database and mock GitHub. |

## 8. Deployment View (Figure 4)

```mermaid
flowchart LR
    subgraph Dev["Developer / user machine"]
        B["Web browser"] -- "http://127.0.0.1:8000" --> U["uvicorn<br/>src.main:app"]
        U --> F[("repolens.db")]
    end
    U -- "HTTPS" --> G["api.github.com"]
```

*Figure 4 — RepoLens currently runs as one local process. No external database server is
needed.*

## 9. Planned vs. Actual Architecture

| Aspect | Planned (Week 3) | Actual (Week 5) | Reason for change |
|---|---|---|---|
| Layers | Analyzer, API, storage, UI | Same + separate `github_client.py` and `config.py` | GitHub access grew complex enough (URL parsing, error mapping, file limits) to deserve its own module; config was centralised so tests and deployment can override it. |
| Stored data | Full report | Summary metrics only | Avoid storing possibly sensitive source code; smaller DB. |
| GitHub traversal | Whole repository | Single directory, max 10 files | GitHub's unauthenticated rate limit is 60 requests/hour; each file costs one request. Recursive traversal is future work (FR-17). |

## 10. Known Architectural Limitations

- The dashboard builds HTML with `innerHTML` from server data (e.g. filenames). A filename
  containing HTML would be rendered — this should be escaped or `textContent` should be used.
- Only the first GitHub report is rendered in the dashboard (FR-16 planned).
- No authentication; intended for local / trusted use (A-04).

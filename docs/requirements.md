# RepoLens — Requirements Specification

**Project:** RepoLens: Automated Static Code Quality & Complexity Analyzer
**Roadmap phase:** Week 2 — Requirements Engineering and Planning
**Status column:** ✅ implemented · 🟡 partially implemented · ⬜ planned

---

## 1. Problem Summary

Students and junior developers often write Python functions that are hard to test and
maintain (deeply nested branches, long chains of conditions) and sometimes commit
credentials such as API keys directly into source code. Professional tools that detect
these problems exist, but they are usually command-line tools aimed at experienced
developers and give no simple, visual, per-function overview.

RepoLens is a web application that analyses Python source code (pasted directly or
fetched from a public GitHub URL), reports the cyclomatic complexity of each function,
flags likely hardcoded credentials, and keeps a history of past scans.

## 2. Stakeholders and Users

| Stakeholder | Interest |
|---|---|
| Student / junior developer | Check their own code before submitting or committing it |
| Instructor / teaching assistant | Quickly see which functions in a submission are too complex |
| Code reviewer | Get a fast first-pass overview of a public Python repository |
| Project supervisor | Evaluate the engineering quality of the graduation project |

## 3. Functional Requirements

| ID | Requirement | Priority | Status | Implemented in |
|---|---|---|---|---|
| FR-01 | The system shall accept Python source code pasted by the user together with an optional filename. | Must | ✅ | `POST /api/analyze`, `static/index.html` |
| FR-02 | The system shall reject empty or whitespace-only input with a clear error message. | Must | ✅ | `analyzer.analyze_python_code` |
| FR-03 | The system shall reject code that is not valid Python and report the line number of the syntax error. | Must | ✅ | `analyzer.analyze_python_code` |
| FR-04 | The system shall calculate the cyclomatic complexity of every function and async function, including methods and nested functions. | Must | 🟡 (`match/case`, `assert` and comprehensions not yet counted) | `_SingleFunctionComplexityVisitor` |
| FR-05 | The system shall classify each function as Low (≤5), Moderate (6–10) or High (>10, refactor recommended). | Must | ✅ | `_rate_complexity` |
| FR-06 | The system shall report file-level metrics: non-empty, non-comment lines of code, number of functions, average complexity and maximum complexity. | Must | ✅ | `analyze_python_code` |
| FR-07 | The system shall detect string literals of at least 6 characters assigned to variables whose names suggest a credential (e.g. `api_key`, `password`, `secret`, `token`) and report them as warnings with line numbers. | Must | 🟡 (plain assignments only) | `analyze_python_code` |
| FR-08 | The system shall ignore obvious placeholder values (e.g. `changeme`, `your_api_key`, `placeholder`) to reduce false positives. | Should | ✅ | `SAFE_PLACEHOLDERS` |
| FR-09 | The system shall accept a public GitHub URL to a repository, directory or single `.py` file and analyse the Python files found there. | Must | ✅ | `POST /api/analyze-github`, `github_client.py` |
| FR-10 | The system shall reject GitHub URLs that do not match the expected format. | Must | ✅ | `parse_github_url` |
| FR-11 | The system shall report a meaningful error when a GitHub repository/path does not exist (404), the API rate limit is exceeded (403), or GitHub cannot be reached (502). | Must | ✅ | `main.analyze_github_repo` |
| FR-12 | The system shall store a summary of every completed scan (filename, source type, LOC, function count, average and maximum complexity, warning count, timestamp) persistently. | Must | ✅ | `database.save_scan` |
| FR-13 | The system shall display the most recent scans (newest first). | Must | ✅ | `GET /api/scans` |
| FR-14 | The system shall allow the user to delete a stored scan and return 404 if the scan does not exist. | Should | ✅ | `DELETE /api/scans/{id}` |
| FR-15 | The system shall provide a browser-based dashboard for all of the above functions. | Must | ✅ | `static/index.html` |
| FR-16 | The system shall display results for **all** files analysed from a GitHub directory, not only the first. | Should | ✅ | File switcher in `static/index.html` |
| FR-17 | The system shall analyse Python files in sub-directories of a GitHub repository (recursive traversal). | Could | ⬜ | — |

## 4. Non-Functional Requirements

| ID | Category | Requirement | Verification |
|---|---|---|---|
| NFR-01 | Performance | The analyzer should process a 1,000-line Python file in under 1.5 seconds on a standard laptop. | Test T06 |
| NFR-02 | Performance | A request to GitHub shall time out after a configurable period (default 10 s) instead of hanging. | `REQUEST_TIMEOUT_SECONDS` |
| NFR-03 | Security | User-submitted code shall only be **parsed** (`ast.parse`), never executed. | Code review of `analyzer.py` |
| NFR-04 | Security | No secrets (e.g. `GITHUB_TOKEN`) shall be stored in the repository; they are read from environment variables. | `.gitignore`, `config.py` |
| NFR-05 | Security | All database queries shall use parameterised statements to prevent SQL injection. | Code review of `database.py` |
| NFR-06 | Reliability | Invalid user input shall never crash the server; it shall produce an HTTP 4xx response with a readable message. | Test T04 |
| NFR-07 | Resource limits | At most `MAX_REPO_FILES` (default 10) files shall be downloaded per GitHub request to respect the GitHub API rate limit. | `config.py` |
| NFR-08 | Maintainability | Analysis, persistence, GitHub access and HTTP layers shall live in separate modules. | `src/` structure |
| NFR-09 | Portability | The system shall run on Windows, macOS and Linux with Python 3.11+ and no external database server. | Peer reproducibility test (Week 7) |
| NFR-10 | Testability | Automated tests shall run with a single command (`pytest`) and shall not modify the developer's real database. | Tests (see bug-fix stage in `docs/development-stages.md`) |
| NFR-11 | Usability | Error messages shall be shown in the dashboard in plain language. | `showError()` in `index.html` |
| NFR-12 | Security | Data shown in the dashboard (file names, function names) shall be HTML-escaped so it is displayed as text, never run. | `esc()` in `index.html` |
| NFR-13 | Usability | The dashboard shall be usable on screens down to 390 px wide and fully operable with the keyboard. | Manual check |

## 5. Constraints

- **C-01** Only Python source code is analysed (the analyzer is built on Python's `ast` module).
- **C-02** Unauthenticated GitHub API access is limited to 60 requests per hour per IP address; a `GITHUB_TOKEN` raises this limit.
- **C-03** Only **public** GitHub repositories are supported.
- **C-04** The project must be completed by one student within the nine-week graduation project schedule.
- **C-05** SQLite is used, so the system is intended for a single user / single instance, not concurrent multi-user deployment.

## 6. Assumptions

- **A-01** Users have a modern web browser and network access to `api.github.com`.
- **A-02** Analysed code is syntactically valid Python 3; Python 2 code will be reported as a syntax error.
- **A-03** Variable names are a reasonable signal for credentials; secrets stored under neutral names will not be detected.
- **A-04** The application is run locally or on a trusted network (there is no user authentication).

## 7. User Stories

| ID | User story | Acceptance criteria | Related FR |
|---|---|---|---|
| US-01 | As a **student**, I want to paste my Python code and see the complexity of each function, so that I know which functions to simplify. | Pasting valid code shows a table of functions with line, complexity and rating. | FR-01, FR-04, FR-05 |
| US-02 | As a **student**, I want to be warned when I hard-code an API key, so that I don't leak it on GitHub. | Code with `API_KEY = "sk-..."` shows a warning with the line number; `label = "Enter password"` shows none. | FR-07, FR-08 |
| US-03 | As an **instructor**, I want to paste a GitHub link to a student's repository, so that I can review it without cloning it. | A valid public URL returns reports; a wrong URL shows a clear error. | FR-09 – FR-11 |
| US-04 | As a **user**, I want to see my previous scans, so that I can compare results after refactoring. | History lists scans newest first with LOC, average complexity and warning count. | FR-12, FR-13 |
| US-05 | As a **user**, I want to delete old scans, so that my history stays relevant. | Clicking Delete removes the row; deleting a non-existent ID returns 404. | FR-14 |
| US-06 | As a **user**, I want clear errors when I submit empty or broken code, so that I know what to fix. | Empty input and syntax errors return 422 with a message including the line number. | FR-02, FR-03 |

## 8. Use Case Overview

```mermaid
flowchart LR
    U([User / Student]):::actor
    I([Instructor]):::actor
    GH[(GitHub REST API)]:::ext

    subgraph RepoLens
      UC1(Analyze code snippet)
      UC2(Analyze GitHub URL)
      UC3(View scan history)
      UC4(Delete scan)
      UC5(Detect hardcoded secrets)
    end

    U --> UC1
    U --> UC2
    U --> UC3
    U --> UC4
    I --> UC2
    I --> UC3
    UC1 -. includes .-> UC5
    UC2 -. includes .-> UC5
    UC2 --> GH

    classDef actor fill:#eef,stroke:#336;
    classDef ext fill:#fee,stroke:#933;
```

## 9. Milestones

| Week | Milestone | Status |
|---|---|---|
| 1 | Problem definition, repository, initial README | ✅ |
| 2 | Requirements (this document) | ✅ |
| 3 | Architecture & technology decisions (`docs/architecture.md`) | ✅ |
| 4 | Stage 1 — working analyzer prototype | ✅ |
| 5 | Stages 2–3 — persistence, GitHub integration, dashboard | ✅ |
| 6 | Testing & validation, Stage 4 | 🟡 in progress |
| 7 | Reproducibility, peer install test, Stage 5 | ⬜ |
| 8 | Report completion, professional README | ⬜ |
| 9 | Final demo, pitch, CV and LinkedIn material | ⬜ |

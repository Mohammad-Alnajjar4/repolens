# Testing and Validation

**Roadmap phase:** Week 6 — Testing and Validation

**Result:** 27 automated test cases pass, from 15 test functions (T01–T15), several of
which run with more than one input. The full output is in
`evidence/week-06/pytest-results-full.txt`.

## 1. Testing Strategy

RepoLens has three parts with different risks, so each is tested at the level where
its bugs show up.

| Level | What is tested | Why this level | Tools | Tests |
|---|---|---|---|---|
| Unit | `analyzer.py`: complexity counting, ratings, secret detection, input validation | The core logic is pure (no I/O), so it can be tested directly with small, exact inputs | pytest | T01, T02, T06, T13, T14 |
| Unit (with a fake network) | `github_client.py`: URL parsing, HTTP error handling, file filtering | Real GitHub calls are slow, rate-limited and can't be made to fail on demand. `httpx.MockTransport` returns any response offline. | pytest, httpx.MockTransport | T08a, T08b, T09, T12 |
| API / integration | FastAPI routes + SQLite together: status codes, saving, listing, deleting | Checks that the layers work together and that every error reaches the user as the right HTTP status | FastAPI `TestClient`, temporary SQLite database | T03, T04, T05, T07, T08c, T10, T11, T15 |
| Boundary | Empty input, syntax errors, invalid URLs, unknown IDs, file limits | Errors cluster at the edges of valid input | pytest parametrize | T04, T09, T11, T12 |
| Performance | Analysis time for a 1,000-line file | Verifies NFR-01 | `time.perf_counter` | T06 |
| Manual UI check | Dashboard in a browser: analyse, GitHub tab, history, delete, theme | The page is plain HTML/JS; automated browser tests (Playwright) are planned future work | Browser | Section 4 |

**Test isolation.** Every API test gets its own temporary SQLite database through the
`client` fixture in `tests/conftest.py`, so tests never touch the real `repolens.db`
(NFR-10, fixed in issue #1). No test needs internet access.

**Checking that the tests catch bugs.** Three bugs were introduced on purpose and the
suite was run each time. In every case exactly the intended test failed, then the code
was restored:

| Deliberate bug | Test that failed |
|---|---|
| History sorted oldest first (`ORDER BY id ASC`) | T10 |
| GitHub 403 returned as HTTP 500 | T08c (403 case) |
| `MAX_REPO_FILES` limit removed | T09a |

## 2. Running the Tests

```bash
pytest -v
```

On Windows, if pytest reports `PermissionError` on its temporary folder:

```powershell
.venv\Scripts\python -m pytest -v --basetemp="$env:TEMP\repolens-pytest" -p no:cacheprovider
```

## 3. Test Cases

Component names: **A** = `analyzer.py`, **G** = `github_client.py`, **API** = `main.py`
routes, **DB** = `database.py`, **UI** = `static/index.html`.

| ID | Component | Objective | Input | Expected result | Actual result | Status |
|---|---|---|---|---|---|---|
| T01 | A | Complexity counts `if`, `and`, `for` | Function with `if x > 0 and y > 0:` and a `for` loop | Complexity = 4 | 4 | Pass |
| T02 | A | Real secrets flagged; harmless labels not | `API_KEY = "sk-secret-token-12345"`, `USER_LABEL = "Enter password"` | 1 warning, for `API_KEY` | 1 warning, `API_KEY` | Pass |
| T03 | API + DB | Analyse, save and delete a scan | POST `/api/analyze`, then DELETE `/api/scans/{id}` | 200, then 200 | 200, 200 | Pass |
| T04 | API | Reject empty and invalid code | Whitespace only; `def broken(:` | 422 for both | 422, 422 | Pass |
| T05 | G + API | Parse a file URL; analyse mocked GitHub files | `.../blob/main/app.py`; one mocked file | Owner/repo/branch/path parsed; max complexity 2 | As expected | Pass |
| T06 | A | Performance (NFR-01) | 500 functions, 1,000 lines | Under 1.5 s | Well under 1.5 s | Pass |
| T07 | API + DB | Tests use the temporary database (regression, issue #1) | POST `/api/analyze` with patched `DB_PATH` | Row in the temporary database | Row found | Pass |
| T08a | G | GitHub HTTP errors become clear exceptions | Fake GitHub answers 404 / 403 | `LookupError` / `PermissionError` | As expected | Pass |
| T08b | G | Network failure is handled | Fake connection refused | `ConnectionError` | `ConnectionError` | Pass |
| T08c | API | Each GitHub failure gives the right HTTP status | Not found, rate limit, network, no `.py` files | 404, 403, 502, 422 + message | As expected | Pass |
| T09a | G | Directory listing keeps only `.py` files, up to the limit | 3 `.py`, 1 `.md`, 1 folder; limit 2 | `a.py`, `b.py` only | `a.py`, `b.py` | Pass |
| T09b | G | A single non-Python file is rejected | `.../blob/main/notes.txt` | `ValueError` "not a Python" | As expected | Pass |
| T10 | API + DB | History is newest first | 3 scans: first, second, third | third, second, first | third, second, first | Pass |
| T11 | API + DB | Deleting an unknown scan | DELETE `/api/scans/999999` | 404 "Scan record not found." | 404 + message | Pass |
| T12a | G | Accepted URL forms | Repo URL, `.git` URL, `tree/main/...` URL | Correct owner, repo, branch, path | As expected | Pass |
| T12b | G | Rejected URL forms | GitLab URL, missing scheme, plain text | `ValueError` "Invalid GitHub URL" | As expected | Pass |
| T13 | A | Nested function doesn't inflate parent | `outer` containing `inner` with one `if` | outer = 1, inner = 2 | outer = 1, inner = 2 | Pass |
| T14 | A | Placeholders and short values ignored (FR-08) | `"changeme"`, `"abc"`, `"your_api_key"`, non-secret name | No warnings | No warnings | Pass |
| T15 | UI | Dashboard is served | GET `/` | 200, HTML containing "RepoLens" | As expected | Pass |

## 4. Manual Dashboard Check

Carried out in the browser with `examples/demo_shop.py`.

| ID | Action | Expected result | Status |
|---|---|---|---|
| M01 | Paste `demo_shop.py`, click **Analyze code** | 6 functions; `classify_user` = 13 (High), `validate_signup` = 8 (Moderate); 2 warnings (lines 9 and 10) | TODO |
| M02 | Check the annotated source view | Complexity badge on each `def` line; lines 9 and 10 highlighted | TODO |
| M03 | GitHub tab: `https://github.com/psf/requests/blob/main/src/requests/models.py` | Report for `models.py` | TODO |
| M04 | GitHub tab: `https://gitlab.com/someone/project` | Plain-language error about the link | TODO |
| M05 | Click **Delete** in the history | Row disappears | TODO |
| M06 | Click the theme switch, then reload | Theme changes and is kept after reload | TODO |
| M07 | Narrow the window to phone width | No sideways scrolling; everything readable | TODO |

## 5. Failures and Corrections

| Failure | Diagnosis | Correction | Verified by |
|---|---|---|---|
| Running `pytest` created or changed the real `repolens.db` | Default arguments `db_path=DB_PATH` were fixed at import time, so the test fixture's patch had no effect | Read `DB_PATH` when each function is called (issue #1, pull request #2) | T07 failed before the fix and passes after it |

## 6. Known Gaps

- `match`/`case`, `assert` and comprehensions are not counted in complexity (documented in
  `docs/architecture.md`); there are no tests for them yet because the behaviour is not
  implemented.
- Secret detection misses annotated assignments and attributes; same reason.
- No automated browser (Playwright) tests yet; the dashboard is checked manually (Section 4).

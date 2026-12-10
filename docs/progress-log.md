# Weekly Progress Log

**Student:** Mohammed Alnajjar
**Project:** RepoLens: Automated Static Code Quality & Complexity Analyzer

This log follows section 17 of the graduation project roadmap. Entries are newest first.
Commit hashes link the log to the GitHub history. Where AI assistance was used, the
entry says so, as section 3 of the roadmap allows.

> ✏️ **To complete:** confirm the roadmap week number for each entry and fill in the
> `TODO` fields that only you know.

---

## Entry — 10 December 2026

| Field | Record |
|---|---|
| **Week** | TODO (Weeks 6–7) |
| **Tasks planned** | Merge the test database fix; record Windows test evidence; improve the dashboard; complete the Week 6 testing documentation; start Week 7 reproducibility work. |
| **Tasks completed** | • Opened issue #1 and merged pull request #2 (test database isolation).<br>• Recorded Windows test evidence: 7 passed.<br>• Redesigned the dashboard: annotated source view, sorted function table, all GitHub files shown, HTML escaping, responsive layout (branch `feature/dashboard-redesign`).<br>• Added a light/dark theme switch.<br>• Moved the shared test fixture to `tests/conftest.py`.<br>• Added tests T08–T15: 27 test cases in total.<br>• Wrote `docs/testing.md`, `.env.example` and `examples/demo_shop.py`. |
| **GitHub commits** | `3f2085f` (merge PR #2), `5ecb54f`, dashboard commits on `feature/dashboard-redesign`, and the commits on `feature/testing-and-reproducibility` |
| **Problems encountered** | 1. On Windows, `pytest` failed with `PermissionError: [WinError 5]` on `AppData\Local\Temp\pytest-of-alnaj`; the folder couldn't be deleted, even with `takeown`.<br>2. Test evidence was committed to `main` before the fix was merged, so it showed 6 tests instead of 7.<br>3. Git commands failed because PowerShell had opened in `C:\Windows\System32` instead of the project folder. |
| **Solutions attempted** | 1. Ran pytest with `--basetemp="$env:TEMP\repolens-pytest" -p no:cacheprovider` to use a fresh temporary folder (documented in `docs/testing.md`).<br>2. Undid the commit with `git revert` (no history rewritten), merged the pull request, then re-recorded the evidence: 7 passed.<br>3. Changed to the project folder before running Git. |
| **References consulted** | FastAPI testing documentation; HTTPX documentation (`MockTransport`); pytest documentation (fixtures, `conftest.py`, `--basetemp`); GitHub Docs (pull requests, linking issues with "Fixes #1") |
| **Tests performed** | Full suite: 27 passed. Three bugs were introduced on purpose to check the new tests; each was caught by the intended test (T10, T08c, T09a). Manual dashboard checks M01–M07: TODO. |
| **Report sections updated** | TODO (Testing and Results; Implementation) |
| **AI assistance** | Claude drafted the dashboard redesign, the new tests and the testing document, and explained the Windows and Git errors. |
| **Next week's plan** | Merge both feature branches; add screenshots; run the peer reproducibility test; write the Stage 5 record; finish the report chapters for Weeks 6–7. |

---

## Entry — 7 December 2026

| Field | Record |
|---|---|
| **Week** | TODO (Week 6) |
| **Tasks planned** | Bring the documentation up to the roadmap's requirements; fix the first bug found in testing. |
| **Tasks completed** | • Requirements specification (`docs/requirements.md`).<br>• Architecture document with diagrams (`docs/architecture.md`).<br>• README expanded to all 18 sections.<br>• References (`docs/references.md`).<br>• Development stage records for Stages 1–3.<br>• Fixed the test database isolation bug with a regression test (T07). |
| **GitHub commits** | `835ed97`, `03307f8`, `3119313`, `b711d15`, `9b20225`, `81f8332`, `ad9a760` (merge), `c4aa5b9`, `4adfe89`, `74270fe` |
| **Problems encountered** | Running `pytest` created or changed the real `repolens.db`, even though the test fixture pointed `DB_PATH` at a temporary file. |
| **Solutions attempted** | Found that Python fixes default arguments when a function is defined, so `db_path=DB_PATH` kept the original path. Changed the default to `None` and read `DB_PATH` when each function is called. Wrote T07 first; it failed before the fix and passed after it. |
| **References consulted** | McCabe (1976); Watson & McCabe, NIST SP 500-235 (1996); Meli et al., NDSS 2019; Radon documentation; Python `ast` documentation |
| **Tests performed** | 7 tests, all passing after the fix. |
| **Report sections updated** | TODO (Requirements; System Design; Testing) |
| **AI assistance** | Claude reviewed the repository against the roadmap, drafted the documentation, and found and fixed the database isolation bug. |
| **Next week's plan** | Create the GitHub issue and pull request for the fix; record test evidence on Windows. |

---

## Entry — 25 November 2026

| Field | Record |
|---|---|
| **Week** | TODO (Weeks 1–5) |
| **Tasks planned** | TODO |
| **Tasks completed** | • Created the repository and the initial README.<br>• Implemented the analyzer (complexity and secret detection), SQLite persistence, the FastAPI REST API, GitHub integration and the dashboard.<br>• Wrote tests T01–T06. |
| **GitHub commits** | `ddc0e93`, `55a39ec`, `b47ac5f`, `1899bf0` |
| **Problems encountered** | TODO (see the problems recorded in `docs/development-stages.md`, Stages 1–3) |
| **Solutions attempted** | TODO |
| **References consulted** | TODO |
| **Tests performed** | T01–T06: 6 passed (`evidence/week-06/pytest-results.txt`) |
| **Report sections updated** | TODO |
| **AI assistance** | TODO |
| **Next week's plan** | TODO |

---

## Template for the next entry

| Field | Record |
|---|---|
| **Week** | |
| **Tasks planned** | |
| **Tasks completed** | |
| **GitHub commits** | |
| **Problems encountered** | |
| **Solutions attempted** | |
| **References consulted** | |
| **Tests performed** | |
| **Report sections updated** | |
| **AI assistance** | |
| **Next week's plan** | |

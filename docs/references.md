# References

References are in IEEE style. The bibliographic details and DOIs below were checked
against the publishers' or authors' pages (December 2026).

## Academic Sources

[1] T. J. McCabe, "A Complexity Measure," *IEEE Transactions on Software Engineering*,
vol. SE-2, no. 4, pp. 308–320, Dec. 1976. doi: 10.1109/TSE.1976.233837.
— *Defines cyclomatic complexity; the basis of RepoLens's complexity metric (FR-04).*

[2] A. H. Watson and T. J. McCabe, *Structured Testing: A Testing Methodology Using the
Cyclomatic Complexity Metric*, D. R. Wallace, Ed., NIST Special Publication 500-235,
National Institute of Standards and Technology, Gaithersburg, MD, Sept. 1996.
doi: 10.6028/NIST.SP.500-235.
— *Explains how to count decision points and the commonly used threshold of 10, which
RepoLens uses for its "High (Refactor Recommended)" rating (FR-05).*

[3] D. Landman, A. Serebrenik, and J. J. Vinju, "Empirical Analysis of the Relationship
between CC and SLOC in a Large Corpus of Java Methods," in *Proc. 30th IEEE Int. Conf.
on Software Maintenance and Evolution (ICSME)*, Victoria, BC, Canada, 2014, pp. 221–230.
doi: 10.1109/ICSME.2014.44.
— *Shows that complexity is not redundant with lines of code, which justifies reporting
both (FR-06).*

[4] M. Meli, M. R. McNiece, and B. Reaves, "How Bad Can It Git? Characterizing Secret
Leakage in Public GitHub Repositories," in *Proc. Network and Distributed System Security
Symposium (NDSS)*, San Diego, CA, USA, Feb. 2019.
— *Large-scale evidence that secrets are leaked on GitHub constantly; motivates the
secret-detection feature (FR-07).*

[5] A. Rahman, C. Parnin, and L. Williams, "The Seven Sins: Security Smells in
Infrastructure as Code Scripts," in *Proc. 41st IEEE/ACM Int. Conf. on Software
Engineering (ICSE)*, Montréal, QC, Canada, 2019, pp. 164–175.
doi: 10.1109/ICSE.2019.00033.
— *Identifies hard-coded secrets as a common security smell and uses static analysis
to detect it, which is the same approach RepoLens takes.*

[6] M. Shepperd, "A Critique of Cyclomatic Complexity as a Software Metric,"
*Software Engineering Journal*, vol. 3, no. 2, pp. 30–36, 1988.
— *Discusses the limitations of the metric; used in the report's Limitations section.*

## Technical and Industry Sources

[7] Python Software Foundation, "`ast` — Abstract Syntax Trees," *Python 3 Documentation*.
[Online]. Available: https://docs.python.org/3/library/ast.html

[8] Python Software Foundation, "`sqlite3` — DB-API 2.0 interface for SQLite databases,"
*Python 3 Documentation*. [Online]. Available: https://docs.python.org/3/library/sqlite3.html

[9] S. Ramírez, "FastAPI Documentation." [Online]. Available: https://fastapi.tiangolo.com/

[10] GitHub, Inc., "REST API endpoints for repository contents," *GitHub Docs*. [Online].
Available: https://docs.github.com/en/rest/repos/contents

[11] GitHub, Inc., "Rate limits for the REST API," *GitHub Docs*. [Online].
Available: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api

[12] Encode, "HTTPX Documentation." [Online]. Available: https://www.python-httpx.org/

[13] pytest-dev, "pytest Documentation." [Online]. Available: https://docs.pytest.org/

[14] Pydantic, "Pydantic Documentation." [Online]. Available: https://docs.pydantic.dev/

[15] OWASP Foundation, "Secrets Management Cheat Sheet," *OWASP Cheat Sheet Series*.
[Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html

[16] Radon contributors, "Radon Documentation — Introduction to Code Metrics." [Online].
Available: https://radon.readthedocs.io/en/latest/intro.html
— *A reference implementation for cross-checking RepoLens's complexity scores.*

## Where Each Reference Is Used

| Topic | References |
|---|---|
| Problem statement and motivation | [4], [5] |
| Complexity metric definition and thresholds | [1], [2], [16] |
| Why report LOC as well as complexity | [3] |
| Limitations of the metric | [6] |
| Secret handling best practice | [15] |
| Implementation | [7]–[14] |

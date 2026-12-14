# Residual risks — proposed disposition, human acceptance pending
| Risk | Owner role | Resolution milestone | Acceptance evidence |
|---|---|---|---|
| Real parser coverage including TSX | Code intelligence developer | UOW-05 | Representative fixtures, error coverage |
| GitLab 14.x live delivery/auth | Integration developer | UOW-03 | Authenticated replay and revision tests |
| KB MCP immutable SHA | Knowledge developer | UOW-08 | Exact revision retrieval or explicit fallback |
| SQLite contention and recovery | Persistence developer | UOW-11 | Restart, lease fencing, load tests |
| MySQL portability | Architect | MVP4 | Migration and parity tests |
| Dependency reproducibility | Foundation developer | G2/G3 | Direct pins now; transitive lock and fresh CI |
| Deprecated Actions and HTTPX | Foundation developer | UOW-01 | Supported versions and green CI |
No risk accepted automatically. G2 approval remains human. PRs must be integrated in dependency order after review.

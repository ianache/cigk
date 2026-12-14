# G2 — Implementation readiness
Status: DRAFT / verification pending. Baseline G1 ae1a1e1. Scaffolding is minimal liveness and empty migration, not MVP functionality. Install: python -m pip install -e '.[dev]'; alembic upgrade head; pytest; ruff check .; uvicorn cikg.api:app. Dependency ranges provisional; lock after compatibility spikes. No tests executed by authoring agent.
## Execution DAG
01 → 02 → parallel {03→04→05→06, 07, 08} → 09 → 10 → 11.
Spikes S01 parser six languages, S02 GitLab 14.x/GitHub delivery and revision contracts, S03 KB immutable SHA access, S04 SQLite concurrency and migration portability. Each records environment, fixture, command, result, limitation, decision. S01 before 05; S02 before 03; S03 before 08; S04 before 02. No production credentials in fixtures.
## G2 acceptance
CI green, reproducible install, migration smoke, UOW review, spike evidence or explicit human-approved deferred risk, baseline integration order PR1→PR2→PR3. G2 not approved. G3 implementation requires human authorization.
## Backlog
- [UOW-01](uow/UOW-01.md): Foundation — RF12
- [UOW-02](uow/UOW-02.md): Registry — RF01/02
- [UOW-03](uow/UOW-03.md): Durable ingestion — RF03/12
- [UOW-04](uow/UOW-04.md): Git revisions — RF04
- [UOW-05](uow/UOW-05.md): Syntax adapters — RF05/06
- [UOW-06](uow/UOW-06.md): Structural diff — RF07
- [UOW-07](uow/UOW-07.md): Impact resolver — RF08
- [UOW-08](uow/UOW-08.md): Knowledge adapter — RF09
- [UOW-09](uow/UOW-09.md): Context builder — RF10
- [UOW-10](uow/UOW-10.md): MCP gateway — RF11
- [UOW-11](uow/UOW-11.md): Integration verification — RF01–12

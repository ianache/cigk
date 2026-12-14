# G2 CI verification
Verified baseline: e27a09d3016f69a6e50bac96984adedf4cdb45f0.
Push run 49211235601 and PR run 49211241143: success.
PR job 151391208753: install, Ruff, pytest, Alembic upgrade/downgrade/upgrade all successful. Python 3.12.16; 1 test passed in 0.71s, 1 warning; total coverage 73% (API 100%, DB 0%). Empty migration baseline only. Evidence: https://github.com/ianache/cigk/actions/runs/49211241143/job/151391208753
Warnings: Starlette httpx deprecation, Node 20 action deprecation. Dependency locking, four spikes, integration and G2 approval remain pending. This evidence applies to the tested commit, not subsequent revisions.

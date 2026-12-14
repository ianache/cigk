"""Local feasibility probes; not production integration certification."""
import hashlib
import sqlite3
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pytest


@pytest.mark.parametrize(
    ("module", "sample", "factory"),
    [
        ("tree_sitter_java", b"class A { int x; }", "language"),
        ("tree_sitter_python", b"def f():\n    return 1\n", "language"),
        ("tree_sitter_javascript", b"function f() { return 1; }", "language"),
        ("tree_sitter_typescript", b"const x: number = 1;", "language_typescript"),
        ("tree_sitter_kotlin", b"fun f(): Int = 1", "language"),
        ("tree_sitter_dart", b"int f() => 1;", "language"),
    ],
)
def test_s01_parser(module, sample, factory):
    import importlib

    from tree_sitter import Language, Parser

    grammar = importlib.import_module(module)
    parser = Parser(Language(getattr(grammar, factory)()))
    root = parser.parse(sample).root_node
    assert not root.has_error
    assert root.end_byte == len(sample)


def test_s02_git_revision_and_delivery_fixture(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args]).strip()

    git("init", "-b", "main")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "user.name", "Fixture")
    (tmp_path / "a").write_text("base")
    git("add", "a")
    git("commit", "-m", "base")
    base = git("rev-parse", "HEAD")
    git("checkout", "-b", "feature")
    (tmp_path / "a").write_text("feature")
    git("commit", "-am", "feature")
    source = git("rev-parse", "HEAD")
    assert git("merge-base", "main", "feature") == base
    assert source != base
    assert git("show", base.decode() + ":a") == b"base"
    # Provider payload shape fixtures, not live webhook delivery.
    github = {"action": "synchronize", "pull_request": {"head": {"sha": source.decode()}}}
    gitlab = {"object_kind": "merge_request", "object_attributes": {"last_commit": {"id": source.decode()}}}
    assert github["pull_request"]["head"]["sha"] == gitlab["object_attributes"]["last_commit"]["id"]


def test_s03_pinned_git_knowledge(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args]).strip()

    git("init")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "user.name", "Fixture")
    doc = tmp_path / "rule.md"
    doc.write_text("original rule")
    git("add", "rule.md")
    git("commit", "-m", "original")
    sha = git("rev-parse", "HEAD").decode()
    doc.write_text("changed rule")
    git("commit", "-am", "changed")
    pinned = git("show", sha + ":rule.md")
    assert pinned == b"original rule"
    assert hashlib.sha256(pinned).digest() != hashlib.sha256(doc.read_bytes()).digest()
    with pytest.raises(subprocess.CalledProcessError):
        git("show", "invalid-revision:rule.md")


def test_s04_sqlite_wal(tmp_path):
    path = tmp_path / "spike.db"
    with sqlite3.connect(path) as db:
        assert db.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
        db.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, state TEXT NOT NULL)")
        db.executemany("INSERT INTO jobs VALUES (?, 'queued')", [(i,) for i in range(100)])

    def claim(_):
        with sqlite3.connect(path, timeout=5) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT id FROM jobs WHERE state='queued' ORDER BY id LIMIT 1").fetchone()
            if row:
                db.execute("UPDATE jobs SET state='done' WHERE id=?", row)
            return row

    with ThreadPoolExecutor(max_workers=4) as pool:
        claims = list(pool.map(claim, range(100)))
    assert len(set(claims)) == 100
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT count(*) FROM jobs WHERE state='done'").fetchone()[0] == 100
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

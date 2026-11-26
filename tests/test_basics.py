from edge.simulation import generate
from edge.storage import connect, insert


def test_generator_is_reproducible():
    assert list(generate(50, seed=42)) == list(generate(50, seed=42))


def test_energy_monotonic():
    rows = list(generate(100))
    assert all(a["energy_kwh"] <= b["energy_kwh"] for a, b in zip(rows, rows[1:]))


def test_sqlite_relations(tmp_path):
    with connect(str(tmp_path / "test.db")) as db:
        insert(db, next(generate(1)))
        assert db.execute("SELECT COUNT(*) FROM readings").fetchone()[0] == 1
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []

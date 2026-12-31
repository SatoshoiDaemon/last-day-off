"""Experimento sintético em processos locais. Não lê dados ou formatos do cliente."""
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
# Uma estação de campo move-se por três pontos e monta um pluviômetro.
INITIAL = (0, 0, 0, 0, 0, 0)
BUILT = (2, 1, 0, 0, 1, 7)


def state(db):
    return db.execute("SELECT * FROM field").fetchone()


def apply(db, key, action, crash=None):
    with db:
        db.execute("BEGIN IMMEDIATE")
        done = db.execute("SELECT action FROM history WHERE id=?", (key,)).fetchone()
        if done:
            if done[0] != action:
                raise ValueError("identificador reutilizado")
            return
        pos, picked, fibers, spool, gauge, xp = state(db)
        if action == "move" and pos < 2:
            pos += 1
        elif action == "collect" and pos == 1 and not picked:
            picked, fibers = 1, fibers + 3
        elif action == "weave" and fibers >= 3:
            fibers, spool, xp = fibers - 3, spool + 1, xp + 2
        elif action == "build" and pos == 2 and spool and not gauge:
            spool, gauge, xp = spool - 1, 1, xp + 5
        else:
            raise ValueError("pré-condição")
        db.execute("UPDATE field SET pos=?,picked=?,fibers=?,spool=?,gauge=?,xp=?",
                   (pos, picked, fibers, spool, gauge, xp))
        db.execute("INSERT INTO history VALUES (?,?)", (key, action))
        if crash == "before":
            os.kill(os.getpid(), signal.SIGKILL)
    if crash == "after":
        os.kill(os.getpid(), signal.SIGKILL)


def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA synchronous=FULL")
    return db


def check(ok):
    if not ok:
        raise RuntimeError("Invariante violada")


def initialize(path):
    db = connect(path)
    with db:
        db.execute("CREATE TABLE field(pos,picked,fibers,spool,gauge,xp)")
        db.execute("CREATE TABLE history(id TEXT PRIMARY KEY,action TEXT NOT NULL)")
        db.execute("INSERT INTO field VALUES (?,?,?,?,?,?)", INITIAL)
    return db


def trial(path):
    db = initialize(path)
    check(state(db) == INITIAL)
    try:
        apply(db, "invalid", "weave")
    except ValueError:
        check(state(db) == INITIAL)
    else:
        raise RuntimeError("Aceitou fabricação sem recursos")
    apply(db, "a", "move")
    apply(db, "b", "collect")
    check(state(db) == (1, 1, 3, 0, 0, 0))
    apply(db, "c", "weave")
    check(state(db) == (1, 1, 0, 1, 0, 2))
    apply(db, "d", "move")
    before = state(db)
    db.close()
    for point, expected, count in (("before", before, 4), ("after", BUILT, 5)):
        child = subprocess.run([sys.executable, __file__, str(path), point], timeout=20)
        check(child.returncode == -signal.SIGKILL)
        db = connect(path)
        check(db.execute("PRAGMA integrity_check").fetchone() == ("ok",))
        check(state(db) == expected)
        check(db.execute("SELECT count(*) FROM history").fetchone() == (count,))
        db.close()
    db = connect(path)
    apply(db, "e", "build")
    check(state(db) == BUILT and db.execute("SELECT count(*) FROM history").fetchone() == (5,))
    db.close()


if __name__ == "__main__":
    os.umask(0o077)
    work = ROOT / ".local/m2"
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    if len(sys.argv) == 3:
        path = Path(sys.argv[1]).resolve()
        if not path.is_relative_to(work) or sys.argv[2] not in ("before", "after"):
            raise ValueError("contexto de teste inválido")
        apply(connect(path), "e", "build", sys.argv[2])
    else:
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            for i in range(10):
                trial(Path(tmp) / f"field-{i}.db")
        print(json.dumps(dict(sqlite=sqlite3.sqlite_version, trials=10, sigkill=20,
                              integrity_checks=20, retries=10, xp=BUILT[-1])))

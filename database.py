"""
database.py - stores every assessment in a SQLite file (sahay.db).
SQLite needs no installation: the whole database is one file.
"""
import sqlite3, json, os

# Absolute path, so the database is found no matter where you run the app from.
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sahay.db")

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created TEXT DEFAULT CURRENT_TIMESTAMP,
            inputs TEXT, score INTEGER, level TEXT)""")

def save(inputs, result):
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO assessments (inputs, score, level) VALUES (?,?,?)",
                    (json.dumps(inputs), result["score"], result["level"]))

def summary():
    """Everything the dashboard needs, in one call."""
    with sqlite3.connect(DB) as con:
        rows = con.execute("SELECT level, COUNT(*) FROM assessments GROUP BY level").fetchall()
        avg = con.execute("SELECT AVG(score) FROM assessments").fetchone()[0]
        recent = con.execute(
            "SELECT created, score, level FROM assessments ORDER BY id DESC LIMIT 8").fetchall()
    levels = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    levels.update(dict(rows))
    return {
        "levels": levels,
        "total": sum(levels.values()),
        "average": round(avg, 1) if avg is not None else None,
        "recent": [{"created": c, "score": s, "level": l} for c, s, l in recent],
    }

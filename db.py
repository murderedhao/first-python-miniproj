"""Работа с SQLite: схема, подключение, CRUD-операции."""
import sqlite3
from pathlib import Path

from config import COMPONENTS, DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS groups (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS students (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    group_id  INTEGER NOT NULL REFERENCES groups(id)
);
CREATE TABLE IF NOT EXISTS disciplines (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS scores (
    student_id    INTEGER NOT NULL REFERENCES students(id),
    discipline_id INTEGER NOT NULL REFERENCES disciplines(id),
    component     TEXT    NOT NULL,
    points        REAL    NOT NULL,
    PRIMARY KEY (student_id, discipline_id, component)
);
"""


def connect(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def add_group(conn, name):
    cur = conn.execute("INSERT OR IGNORE INTO groups(name) VALUES (?)", (name.strip(),))
    conn.commit()
    if cur.lastrowid and cur.rowcount:
        return cur.lastrowid
    return conn.execute("SELECT id FROM groups WHERE name = ?", (name.strip(),)).fetchone()["id"]


def add_student(conn, full_name, group_id):
    cur = conn.execute(
        "INSERT INTO students(full_name, group_id) VALUES (?, ?)", (full_name.strip(), group_id)
    )
    conn.commit()
    return cur.lastrowid


def add_discipline(conn, name):
    cur = conn.execute("INSERT OR IGNORE INTO disciplines(name) VALUES (?)", (name.strip(),))
    conn.commit()
    if cur.lastrowid and cur.rowcount:
        return cur.lastrowid
    return conn.execute("SELECT id FROM disciplines WHERE name = ?", (name.strip(),)).fetchone()["id"]


def set_score(conn, student_id, discipline_id, component, points):
    """Записать (или перезаписать) баллы за компонент с проверкой диапазона."""
    limits = {code: mx for code, _, mx in COMPONENTS}
    if component not in limits:
        raise ValueError(f"Неизвестный компонент: {component}")
    if not 0 <= points <= limits[component]:
        raise ValueError(f"Баллы должны быть от 0 до {limits[component]}")
    conn.execute(
        """INSERT INTO scores(student_id, discipline_id, component, points)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(student_id, discipline_id, component)
           DO UPDATE SET points = excluded.points""",
        (student_id, discipline_id, component, points),
    )
    conn.commit()
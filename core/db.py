import json
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List
from config import DATA_DIR, DB_PATH


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS findings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL,
                target TEXT NOT NULL,
                target_type TEXT NOT NULL,
                module TEXT NOT NULL,
                summary TEXT NOT NULL,
                data_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (case_id) REFERENCES cases(id)
            );

            CREATE TABLE IF NOT EXISTS relations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL,
                source_entity TEXT NOT NULL,
                relation_type TEXT NOT NULL,
                target_entity TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (case_id) REFERENCES cases(id)
            );
            """
        )
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT OR IGNORE INTO cases (name, description, created_at) VALUES (?, ?, ?)",
            ("default", "Caso general de investigaciones OSINT", now),
        )


def get_or_create_case(name: str, description: str = "") -> int:
    init_db()
    clean_name = name.strip() or "default"
    with get_connection() as conn:
        row = conn.execute("SELECT id FROM cases WHERE name = ?", (clean_name,)).fetchone()
        if row:
            return int(row["id"])
        now = datetime.now(timezone.utc).isoformat()
        cur = conn.execute(
            "INSERT INTO cases (name, description, created_at) VALUES (?, ?, ?)",
            (clean_name, description, now),
        )
        return int(cur.lastrowid)


def save_finding(
    case_name: str,
    target: str,
    target_type: str,
    module: str,
    summary: str,
    data: Dict[str, Any],
) -> int:
    case_id = get_or_create_case(case_name)
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO findings (case_id, target, target_type, module, summary, data_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (case_id, target, target_type, module, summary, json.dumps(data, ensure_ascii=False), now),
        )
        return int(cur.lastrowid)


def save_relation(case_name: str, source: str, relation_type: str, target: str) -> None:
    case_id = get_or_create_case(case_name)
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        exists = conn.execute(
            """
            SELECT 1 FROM relations
            WHERE case_id = ? AND source_entity = ? AND relation_type = ? AND target_entity = ?
            """,
            (case_id, source, relation_type, target),
        ).fetchone()
        if not exists:
            conn.execute(
                """
                INSERT INTO relations (case_id, source_entity, relation_type, target_entity, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (case_id, source, relation_type, target, now),
            )


def list_cases() -> List[Dict[str, Any]]:
    init_db()
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]


def get_case_findings(case_name: str = "default") -> List[Dict[str, Any]]:
    case_id = get_or_create_case(case_name)
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM findings WHERE case_id = ? ORDER BY id DESC",
            (case_id,),
        ).fetchall()
        results = []
        for r in rows:
            item = dict(r)
            item["data"] = json.loads(item.pop("data_json"))
            results.append(item)
        return results


def get_case_relations(case_name: str = "default") -> List[Dict[str, Any]]:
    case_id = get_or_create_case(case_name)
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM relations WHERE case_id = ? ORDER BY id DESC",
            (case_id,),
        ).fetchall()
        return [dict(r) for r in rows]
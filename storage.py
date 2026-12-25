import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

DATA_DIR = Path(os.getenv("DATA_DIR", "./data")).resolve()
CARDS_DIR = DATA_DIR / "cards"
DB_PATH = DATA_DIR / "thebaocao.db"


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                order_code TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL,
                amount_vnd INTEGER NOT NULL,
                customer_email TEXT DEFAULT '',
                payload_json TEXT NOT NULL,
                error_msg TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS processed_txs (
                tx_id TEXT PRIMARY KEY,
                order_code TEXT,
                amount_vnd INTEGER,
                raw_json TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_job(
    job_id: str,
    order_code: str,
    status: str,
    amount_vnd: int,
    payload: Dict[str, Any],
    customer_email: str = "",
    error_msg: str = "",
) -> None:
    now = datetime.utcnow().isoformat()
    data_str = json.dumps(payload, ensure_ascii=False)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO jobs (job_id, order_code, status, amount_vnd, customer_email, payload_json, error_msg, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(job_id) DO UPDATE SET
                status=excluded.status,
                customer_email=excluded.customer_email,
                payload_json=excluded.payload_json,
                error_msg=excluded.error_msg,
                updated_at=excluded.updated_at
            """,
            (job_id, order_code, status, amount_vnd, customer_email, data_str, error_msg, now, now),
        )
        conn.commit()


def _row_to_job(row: Optional[tuple]) -> Optional[Dict[str, Any]]:
    if not row:
        return None
    return {
        "job_id": row[0],
        "order_code": row[1],
        "status": row[2],
        "amount_vnd": row[3],
        "customer_email": row[4] or "",
        "payload": json.loads(row[5]),
        "error_msg": row[6] or "",
        "created_at": row[7],
        "updated_at": row[8],
    }


def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "SELECT job_id, order_code, status, amount_vnd, customer_email, payload_json, error_msg, created_at, updated_at FROM jobs WHERE job_id = ?",
            (job_id,),
        )
        return _row_to_job(cur.fetchone())


def get_job_by_order_code(order_code: str) -> Optional[Dict[str, Any]]:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "SELECT job_id, order_code, status, amount_vnd, customer_email, payload_json, error_msg, created_at, updated_at FROM jobs WHERE order_code = ?",
            (order_code.upper(),),
        )
        return _row_to_job(cur.fetchone())


def update_job_status(job_id: str, status: str, error_msg: str = "") -> None:
    now = datetime.utcnow().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE jobs SET status = ?, error_msg = ?, updated_at = ? WHERE job_id = ?",
            (status, error_msg, now, job_id),
        )
        conn.commit()


def update_job_email(job_id: str, email: str) -> None:
    now = datetime.utcnow().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE jobs SET customer_email = ?, updated_at = ? WHERE job_id = ?",
            (email.strip(), now, job_id),
        )
        conn.commit()


def record_transaction_if_new(tx_id: str, order_code: str, amount_vnd: int, raw_payload: Dict[str, Any]) -> bool:
    """Trả về True nếu là giao dịch mới, False nếu SePay gửi trùng (deduplication)."""
    now = datetime.utcnow().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO processed_txs (tx_id, order_code, amount_vnd, raw_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (str(tx_id), order_code, amount_vnd, json.dumps(raw_payload, ensure_ascii=False), now),
        )
        conn.commit()
        return cur.rowcount == 1


def save_card_png(job_id: str, student_id: str, png_bytes: bytes) -> Path:
    job_dir = CARDS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    path = job_dir / f"{student_id}.png"
    path.write_bytes(png_bytes)
    return path


def load_card_png(job_id: str, student_id: str) -> Optional[bytes]:
    path = CARDS_DIR / job_id / f"{student_id}.png"
    return path.read_bytes() if path.exists() else None


def has_card_png(job_id: str, student_id: str) -> bool:
    return (CARDS_DIR / job_id / f"{student_id}.png").exists()

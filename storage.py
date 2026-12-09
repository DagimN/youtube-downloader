import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("yt_downloader.db")

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS saved_urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                nickname TEXT NOT NULL,
                group_name TEXT NOT NULL DEFAULT 'General',
                is_favorite INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                nickname TEXT,
                media_type TEXT NOT NULL,
                output_format TEXT NOT NULL,
                status TEXT NOT NULL,
                downloaded_at TEXT NOT NULL
            );
            """
        )

def is_url_saved(url: str) -> bool:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM saved_urls WHERE url = ?", (url,)
        ).fetchone()
        return row is not None
    
def save_url(url: str, nickname: str, group_name: str = "General", is_favorite: bool = False) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO saved_urls (url, nickname, group_name, is_favorite, created_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                nickname = excluded.nickname,
                group_name = excluded.group_name,
                is_favorite = excluded.is_favorite
            """,
            (url, nickname, group_name.strip(), int(is_favorite), now),
        )
        
def list_all_urls() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM saved_urls ORDER BY group_name, nickname"
        ).fetchall()

def list_groups() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT group_name FROM saved_urls WHERE group_name != '' ORDER BY group_name"
        ).fetchall()
    return [r["group_name"] for r in rows]

def get_groups_with_counts() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT group_name, COUNT(*) AS url_count
            FROM saved_urls
            WHERE group_name != ''
            GROUP BY group_name
            ORDER BY group_name
            """
        ).fetchall()

def get_urls_by_group(group_name: str) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM saved_urls WHERE LOWER(group_name) = LOWER(?) ORDER BY nickname",
            (group_name,),
        ).fetchall()
        
def delete_url(url_id: int) -> bool:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM saved_urls WHERE id = ?", (url_id,))
        return cur.rowcount > 0


def delete_group(group_name: str, delete_urls: bool = False) -> int:
    with get_connection() as conn:
        if delete_urls:
            cur = conn.execute(
                "DELETE FROM saved_urls WHERE LOWER(group_name) = LOWER(?)",
                (group_name,),
            )
        else:
            cur = conn.execute(
                "UPDATE saved_urls SET group_name = '' WHERE LOWER(group_name) = LOWER(?)",
                (group_name,),
            )
        return cur.rowcount

def toggle_favorite(url_id: int) -> bool | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT is_favorite FROM saved_urls WHERE id = ?", (url_id,)
        ).fetchone()
        if not row:
            return None
        new_val = 0 if row["is_favorite"] else 1
        conn.execute(
            "UPDATE saved_urls SET is_favorite = ? WHERE id = ?", (new_val, url_id)
        )
        return bool(new_val)

def get_favorites() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM saved_urls WHERE is_favorite = 1 ORDER BY group_name, nickname"
        ).fetchall()

def search_by_nickname(query: str) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM saved_urls WHERE LOWER(nickname) LIKE ? ORDER BY nickname",
            (f"%{query.lower()}%",),
        ).fetchall()

def search_urls(query: str) -> list[sqlite3.Row]:
    pattern = f"%{query.lower()}%"
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT * FROM saved_urls
            WHERE LOWER(nickname) LIKE ? OR LOWER(url) LIKE ?
            ORDER BY nickname
            """,
            (pattern, pattern),
        ).fetchall()

def get_nickname_for_url(url: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT nickname FROM saved_urls WHERE url = ?", (url,)
        ).fetchone()
        return row["nickname"] if row else None

def record_history(
    url: str,
    media_type: str,
    output_format: str,
    status: str,
    nickname: str | None = None,
) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if nickname is None:
        nickname = get_nickname_for_url(url)
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO history (url, nickname, media_type, output_format, status, downloaded_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (url, nickname, media_type, output_format, status, now),
        )

def get_history(limit: int = 20) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        
def clear_history() -> int:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM history")
        return cur.rowcount
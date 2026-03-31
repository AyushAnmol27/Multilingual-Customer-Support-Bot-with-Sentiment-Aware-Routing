"""
database/db_manager.py
──────────────────────
Async SQLite database manager.
Handles: users, sessions, support tickets, conversation logs.
"""

import asyncio
import aiosqlite
from datetime import datetime
from loguru import logger
import os


DB_PATH = os.getenv("DB_PATH", "database/chatbot.db")


async def init_db() -> None:
    """Initialize all database tables on startup."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id         INTEGER PRIMARY KEY,
                username        TEXT,
                full_name       TEXT,
                language_code   TEXT DEFAULT 'en',
                created_at      TEXT DEFAULT CURRENT_TIMESTAMP,
                last_active     TEXT DEFAULT CURRENT_TIMESTAMP,
                total_messages  INTEGER DEFAULT 0,
                escalated_count INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS sessions (
                session_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         INTEGER NOT NULL,
                started_at      TEXT DEFAULT CURRENT_TIMESTAMP,
                ended_at        TEXT,
                message_count   INTEGER DEFAULT 0,
                last_intent     TEXT,
                last_sentiment  TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS conversation_logs (
                log_id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         INTEGER NOT NULL,
                session_id      INTEGER,
                role            TEXT NOT NULL,     -- 'user' or 'bot'
                message         TEXT NOT NULL,
                intent          TEXT,
                sentiment       TEXT,
                confidence      REAL,
                timestamp       TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS support_tickets (
                ticket_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         INTEGER NOT NULL,
                username        TEXT,
                full_name       TEXT,
                issue_summary   TEXT NOT NULL,
                intent          TEXT,
                sentiment       TEXT,
                status          TEXT DEFAULT 'open',   -- open / in_progress / resolved
                created_at      TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at      TEXT DEFAULT CURRENT_TIMESTAMP,
                resolved_at     TEXT,
                agent_notes     TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS order_queries (
                query_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         INTEGER NOT NULL,
                order_id        TEXT NOT NULL,
                query_type      TEXT,
                timestamp       TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );
        """)
        await db.commit()
    logger.info("✅ Database initialized successfully")


# ── User Management ──────────────────────────────────────────────────────────

async def upsert_user(user_id: int, username: str, full_name: str, language_code: str = "en") -> None:
    """Insert or update a user record."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO users (user_id, username, full_name, language_code, last_active, total_messages)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 1)
            ON CONFLICT(user_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name,
                last_active = excluded.last_active,
                total_messages = total_messages + 1
        """, (user_id, username or "", full_name or "User", language_code or "en"))
        await db.commit()


async def get_user(user_id: int) -> dict | None:
    """Fetch user record by user_id."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


# ── Conversation Logging ─────────────────────────────────────────────────────

async def log_message(
    user_id: int,
    role: str,
    message: str,
    intent: str = None,
    sentiment: str = None,
    confidence: float = None,
    session_id: int = None,
) -> None:
    """Log a message (user or bot) to conversation_logs."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO conversation_logs
                (user_id, session_id, role, message, intent, sentiment, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, session_id, role, message, intent, sentiment, confidence))
        await db.commit()


# ── Session Management ────────────────────────────────────────────────────────

async def create_session(user_id: int) -> int:
    """Create a new session for a user, return session_id."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO sessions (user_id) VALUES (?)", (user_id,)
        )
        await db.commit()
        return cursor.lastrowid


async def update_session(session_id: int, intent: str = None, sentiment: str = None) -> None:
    """Update session with latest intent/sentiment."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE sessions SET
                message_count = message_count + 1,
                last_intent = COALESCE(?, last_intent),
                last_sentiment = COALESCE(?, last_sentiment)
            WHERE session_id = ?
        """, (intent, sentiment, session_id))
        await db.commit()


async def end_session(session_id: int) -> None:
    """Mark session as ended."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE sessions SET ended_at = ? WHERE session_id = ?",
            (datetime.now().isoformat(), session_id)
        )
        await db.commit()


# ── Support Tickets ──────────────────────────────────────────────────────────

async def create_ticket(
    user_id: int,
    username: str,
    full_name: str,
    issue_summary: str,
    intent: str = None,
    sentiment: str = None,
) -> int:
    """Create a new support ticket, return ticket_id."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO support_tickets
                (user_id, username, full_name, issue_summary, intent, sentiment)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, username or "", full_name or "User", issue_summary, intent, sentiment))
        await db.commit()

        # Increment user's escalated_count
        await db.execute(
            "UPDATE users SET escalated_count = escalated_count + 1 WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()
        return cursor.lastrowid


async def get_open_tickets(limit: int = 20) -> list[dict]:
    """Fetch recent open support tickets (for admin view)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM support_tickets
            WHERE status = 'open'
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]


async def resolve_ticket(ticket_id: int, agent_notes: str = None) -> None:
    """Mark a support ticket as resolved."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE support_tickets SET
                status = 'resolved',
                resolved_at = ?,
                updated_at = ?,
                agent_notes = COALESCE(?, agent_notes)
            WHERE ticket_id = ?
        """, (datetime.now().isoformat(), datetime.now().isoformat(), agent_notes, ticket_id))
        await db.commit()


# ── Order Query Logging ──────────────────────────────────────────────────────

async def log_order_query(user_id: int, order_id: str, query_type: str = "status") -> None:
    """Log an order query for analytics."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO order_queries (user_id, order_id, query_type) VALUES (?, ?, ?)",
            (user_id, order_id, query_type)
        )
        await db.commit()


# ── Analytics ─────────────────────────────────────────────────────────────────

async def get_stats() -> dict:
    """Return basic bot statistics."""
    async with aiosqlite.connect(DB_PATH) as db:
        stats = {}
        queries = {
            "total_users": "SELECT COUNT(*) FROM users",
            "total_messages": "SELECT SUM(total_messages) FROM users",
            "open_tickets": "SELECT COUNT(*) FROM support_tickets WHERE status = 'open'",
            "total_tickets": "SELECT COUNT(*) FROM support_tickets",
            "total_sessions": "SELECT COUNT(*) FROM sessions",
        }
        for key, query in queries.items():
            async with db.execute(query) as cursor:
                row = await cursor.fetchone()
                stats[key] = row[0] or 0
        return stats

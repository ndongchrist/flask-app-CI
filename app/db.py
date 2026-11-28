"""PostgreSQL access: one connection per request, plain SQL."""

import psycopg
import time
from flask import Flask, current_app, g
from psycopg.rows import dict_row

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    author TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""

# def init_app(app: Flask) -> None:
#     app.teardown_appcontext(close_db)
#     with app.app_context():
#         for attempt in range(1, 11):
#             try:
#                 init_db()
#                 break
#             except psycopg.OperationalError as exc:
#                 if attempt == 10:
#                     raise
#                 app.logger.warning("Database not ready (attempt %s/10): %s", attempt, exc)
#                 time.sleep(2)


def get_db() -> psycopg.Connection:
    if "db" not in g:
        g.db = psycopg.connect(
            current_app.config["DATABASE_URL"], autocommit=True, row_factory=dict_row
        )
    return g.db


def close_db(exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db() -> None:
    get_db().execute(SCHEMA)


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()


def add_note(author: str, body: str) -> None:
    get_db().execute("INSERT INTO notes (author, body) VALUES (%s, %s)", (author, body))


def list_notes(limit: int = 30) -> list[dict]:
    cur = get_db().execute(
        "SELECT id, author, body, created_at FROM notes ORDER BY created_at DESC, id DESC LIMIT %s",
        (limit,),
    )
    return cur.fetchall()

"""Web pages and the health check."""

from flask import Blueprint, redirect, render_template, request, url_for

from . import cache, db

bp = Blueprint("main", __name__)

MAX_AUTHOR = 50
MAX_BODY = 500


@bp.get("/")
def index():
    return render_template("index.html", notes=db.list_notes(), visits=cache.count_visit())


@bp.post("/notes")
def create_note():
    author = request.form.get("author", "").strip()
    body = request.form.get("body", "").strip()

    if not author or not body:
        return (
            render_template(
                "index.html",
                notes=db.list_notes(),
                visits=cache.get_visits(),
                error="Add your name and a note, then post it.",
                author=author,
                body=body,
            ),
            400,
        )

    db.add_note(author[:MAX_AUTHOR], body[:MAX_BODY])
    return redirect(url_for("main.index"))


@bp.get("/health")
def health():
    try:
        db.get_db().execute("SELECT 1")
        cache.get_redis().ping()
    except Exception as exc:  # noqa: BLE001 - report any dependency failure
        return {"status": "error", "detail": str(exc)}, 503
    return {"status": "ok"}

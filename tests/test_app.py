from app import db as app_db


def test_health_reports_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_home_page_shows_empty_board(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"The board is empty" in response.data


def test_visits_are_counted_in_redis(client):
    client.get("/")
    response = client.get("/")
    assert b"Viewed 2 times" in response.data


def test_posting_a_note_saves_it_and_shows_it(client, app):
    response = client.post("/notes", data={"author": "Amina", "body": "CI is green!"})
    assert response.status_code == 302

    page = client.get("/")
    assert b"CI is green!" in page.data

    with app.app_context():
        notes = app_db.list_notes()
    assert len(notes) == 1
    assert notes[0]["author"] == "Amina"


def test_empty_note_is_rejected(client, app):
    response = client.post("/notes", data={"author": "Amina", "body": "   "})
    assert response.status_code == 400
    assert b"Add your name and a note" in response.data

    with app.app_context():
        assert app_db.list_notes() == []


def test_long_note_is_truncated(client, app):
    client.post("/notes", data={"author": "Paul", "body": "x" * 600})
    with app.app_context():
        assert len(app_db.list_notes()[0]["body"]) == 500

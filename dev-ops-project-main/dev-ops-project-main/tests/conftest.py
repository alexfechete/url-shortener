import pytest
import db
from app import app


@pytest.fixture
def client(tmp_path):
    original_db = db.DATABASE
    original_testing = app.config["TESTING"]
    db.DATABASE = str(tmp_path / "test_urls.db")
    app.config["TESTING"] = True
    try:
        db.init_db()
        with app.test_client() as test_client:
            yield test_client
    finally:
        db.DATABASE = original_db
        app.config["TESTING"] = original_testing

import pytest
from app import create_app, db


@pytest.fixture
def client(tmp_path):
    database = tmp_path / "test.db"

    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database}",
    })

    with app.test_client() as client:
        yield client

    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"SUBAGZAH NOC INCIDENT & SLA" in response.data


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_incidents_empty(client):
    response = client.get("/api/incidents")
    assert response.status_code == 200
    assert response.json["total"] == 0

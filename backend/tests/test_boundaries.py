import os
import secrets
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

# Set configuration before importing the production application.
_database_dir = TemporaryDirectory()
with patch.dict(os.environ, {
    "DATABASE_URL": f"sqlite:///{Path(_database_dir.name) / 'test.db'}",
    "SECRET_KEY": secrets.token_hex(32),
}):
    from app.api.routes import user, ws
    from app.core.database import Base, SessionLocal, engine
    from app.core.security import create_access_token, create_refresh_token
    from app.models.bus import Bus
    from app.models.stop import Stop
    from app.models.user import User
    from main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
        with SessionLocal() as db:
            db.add_all([
                User(id=1, name="Admin", email="admin@example.com", role="admin"),
                User(id=2, name="Rider", email="rider@example.com", role="user",
                     password_hash="test-fixture"),
                Stop(id=1, name="Hatfield", latitude=-25.7, longitude=28.2),
                Bus(id=1, plate_number="DEMO"),
            ])
            db.commit()
        yield client
    Base.metadata.drop_all(engine)


def headers(user_id):
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user_id)})}"}


def test_public_registration_cannot_assign_admin(client):
    user = {"name": "Demo", "email": "demo@example.com", "password": "test-only-password"}
    assert client.post("/users/create_user", json={**user, "role": "admin"}).status_code == 422
    response = client.post("/users/create_user", json=user)
    assert response.status_code == 200
    assert response.json()["role"] == "user"


def test_profile_excludes_hash_and_deleted_users_are_rejected(client):
    response = client.get("/users/me", headers=headers(2))
    assert response.status_code == 200
    assert "password_hash" not in response.json()
    assert client.get("/users/me", headers=headers(99)).status_code == 401


def test_only_admins_can_update_users(client):
    data = {"id": 2, "role": "admin"}
    assert client.post("/users/update_user", headers=headers(2), json=data).status_code == 403
    assert client.post("/users/update_user", headers=headers(1), json=data).json()["role"] == "admin"


def test_refresh_requires_correct_token_type_and_consumes_once(client, monkeypatch):
    stored = Mock(side_effect=[True, None])
    monkeypatch.setattr(user.redis_client, "set", stored)
    subject = {"sub": "2"}
    access = create_access_token(subject)
    refresh = create_refresh_token(subject)
    assert client.get("/users/me", headers={"Authorization": f"Bearer {refresh}"}).status_code == 401
    assert client.post("/users/refresh", json={"refresh_token": access}).status_code == 401
    assert client.post("/users/refresh", json={"refresh_token": refresh}).status_code == 200
    assert client.post("/users/refresh", json={"refresh_token": refresh}).status_code == 401
    assert stored.call_count == 2
    assert stored.call_args.kwargs["nx"] is True
    assert refresh not in stored.call_args.args[0]


def test_location_requires_admin_and_valid_coordinates(client):
    path = "/buses/1/location"
    assert client.put(path, params={"lat": 0, "lon": 0}).status_code == 401
    assert client.put(path, headers=headers(2), params={"lat": 0, "lon": 0}).status_code == 403
    assert client.put(path, headers=headers(1), params={"lat": 99, "lon": 0}).status_code == 422
    assert client.put("/buses/99/location", headers=headers(1),
                      params={"lat": 0, "lon": 0}).status_code == 404
    assert client.get("/buses/99").status_code == 404
    assert client.put(path, headers=headers(1), params={"lat": 0, "lon": 0}).status_code == 200
    with SessionLocal() as db:
        assert db.get(Bus, 1).latitude == 0


def test_websocket_rejects_non_admin_and_broadcasts_updates(client):
    with pytest.raises(WebSocketDisconnect) as rejected:
        with client.websocket_connect("/ws/bus/1", headers=headers(2)):
            pass
    assert rejected.value.code == 1008

    with client.websocket_connect("/ws/stop/1") as subscriber:
        with client.websocket_connect("/ws/bus/1", headers=headers(1)) as publisher:
            publisher.send_json({"latitude": -25.7, "longitude": 28.2})
            assert subscriber.receive_json()["eta_minutes"] == 0
            publisher.send_json({"latitude": 100, "longitude": 28.2})
            with pytest.raises(WebSocketDisconnect) as invalid:
                publisher.receive_json()
            assert invalid.value.code == 1007
    assert not ws.stop_connections


def test_nearest_stop_distance_matches_selected_stop(client):
    with SessionLocal() as db:
        db.add(Stop(id=2, name="Farther stop", latitude=-26, longitude=28))
        db.commit()
    response = client.get("/stops/nearest", params={"lat": -25.7, "lon": 28.2})
    assert response.status_code == 200
    assert response.json()["stop"]["id"] == 1
    assert response.json()["distance_km"] == 0
    assert response.json()["eta_minutes"] == 0
    with SessionLocal() as db:
        db.query(Stop).delete()
        db.commit()
    assert client.get("/stops/nearest", params={"lat": 0, "lon": 0}).status_code == 404

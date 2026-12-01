"""Run inside the disposable Compose backend to verify the complete rider flow."""

import json
import secrets
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from sqlalchemy import text
from websockets.sync.client import connect

from app.core.database import SessionLocal

BASE_URL = "http://127.0.0.1:8000"
SOCKET_URL = "ws://127.0.0.1:8000"


def request(path, body=None, *, headers=None, expected=200):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(
        BASE_URL + path,
        data=data,
        headers={"Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urlopen(req, timeout=10) as response:
            assert response.status == expected, (path, response.status, expected)
            return json.load(response)
    except HTTPError as error:
        assert error.code == expected, (path, error.code, expected)
        return None


def main():
    email = "smoke@example.invalid"
    credentials = {"email": email, "password": secrets.token_urlsafe(24)}
    assert request("/users/create_user", {"name": "Smoke test", **credentials})["role"] == "user"

    with SessionLocal.begin() as db:
        result = db.execute(
            text("UPDATE users SET role = 'admin' WHERE email = :email"),
            {"email": email},
        )
        assert result.rowcount == 1

    tokens = request("/users/login", credentials)
    refresh = {"refresh_token": tokens["refresh_token"]}
    renewed = request("/users/refresh", refresh)
    request("/users/refresh", refresh, expected=401)
    headers = {"Authorization": f"Bearer {renewed['access_token']}"}
    assert request("/users/me", headers=headers)["role"] == "admin"

    position = {"latitude": -25.7, "longitude": 28.2}
    stop = request("/stops/create_stop", {"name": "Hatfield", **position}, headers=headers)
    route = request("/routes/create_route", {"name": "Demo", "stop_ids": [stop["id"]]}, headers=headers)
    bus = request("/buses/create_bus", {"plate_number": "SMOKE", "route_id": route["id"]}, headers=headers)

    stop_path = f"/ws/stop/{stop['id']}"
    bus_path = f"/ws/bus/{bus['id']}"
    with connect(SOCKET_URL + stop_path) as rider:
        with connect(SOCKET_URL + bus_path, additional_headers=headers) as publisher:
            publisher.send(json.dumps(position))
            eta = json.loads(rider.recv(timeout=10))
    assert eta["bus"]["id"] == bus["id"]
    assert eta["eta_minutes"] == 0
    assert request(f"/stops/{stop['id']}/next-bus") == eta
    print("Compose smoke test passed: PostgreSQL writes, Redis token rotation and WebSocket ETA")


if __name__ == "__main__":
    main()

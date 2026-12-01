# Tshwane Bus Tracker Backend

A FastAPI prototype for answering a commuter's question: how far is the next bus from my stop? Riders can look up stops and subscribe to ETA updates. An authenticated operator can send bus coordinates over WebSocket. This repository contains the backend and demo scripts.

## Local setup

Requires Docker with Compose and Python 3 for generating local secrets. From the repository root, create an untracked root `.env` using a fresh value for each setting. If a local database volume already exists, rotate its PostgreSQL password before switching the connection string. Compose's initialization variable only applies to new volumes.

```bash
umask 077
python3 -c 'import secrets; print("POSTGRES_PASSWORD=" + secrets.token_hex(24)); print("SECRET_KEY=" + secrets.token_hex(32))' > .env
docker compose up --build
```

Open [Swagger UI](http://127.0.0.1:8000/docs). Compose publishes the API to loopback and keeps PostgreSQL and Redis on the container network. Docker excludes environment files from the backend image. For a non-container run, provide `DATABASE_URL`, `SECRET_KEY` and optionally `REDIS_HOST`, `REDIS_PORT` and `REDIS_DB` before starting `uvicorn main:app` from `backend`.

## Demo

1. Register a disposable local account with `POST /users/create_user`. Supply `name`, `email` and a password of 8 to 72 UTF-8 bytes. Public registration grants the rider role.
2. To demo operator actions, use the local database console as its owner and promote only your demo account. Open it with `docker compose exec db psql -U postgres -d tshwane_bus_db`, then run `UPDATE users SET role = 'admin' WHERE email = 'demo@example.com';` with the address you registered.
3. Log in with `POST /users/login`. Send the returned access token in the `Authorization: Bearer ...` header for operator calls. Create a stop with `POST /stops/create_stop`, a route referring to that stop with `POST /routes/create_route`, then a bus referring to that route with `POST /buses/create_bus`. Swagger lists each request schema.
4. Subscribe with `python scripts/listen_stop.py` from `backend`. Publish with `python scripts/simulate_bus.py` and enter an admin access token when prompted. The scripts default to entity ID 1. In an existing database, use the IDs returned when you created the entities.
5. Compare the streamed update with `GET /stops/{stop_id}/next-bus`. The HTTP location endpoint updates stored coordinates. WebSocket publishing updates the coordinates and broadcasts the estimates.

## Architecture and tradeoffs

| Layer | Responsibility |
| --- | --- |
| FastAPI routes and Pydantic schemas | Validate input, enforce role boundaries, shape public responses |
| SQLAlchemy services and PostgreSQL | Store users, routes, stops, buses and their latest coordinates |
| JWT access and refresh tokens | Separate operator/rider authorization from token renewal |
| Redis | Consume each refresh token ID atomically and expire the marker after seven days |
| WebSocket handlers | Validate operator coordinates, persist them and publish ETA snapshots to riders |

The ETA uses straight-line Haversine distance at a constant 40 km/h. It currently considers buses across all routes. It omits schedules, traffic, route geometry and stop order. The WebSocket subscriber registry is process-local, so the live demo runs with one worker. A multi-worker rollout would need shared event distribution and a durable refresh-revocation policy. Table creation runs at startup for the demo. A deployment with existing data needs migrations.

Access tokens last 15 minutes. Publisher sessions require a valid admin bearer token on every update. Clients obtaining a new access token should reconnect. Existing tokens must be replaced after rotating the signing key or adopting typed tokens. Keep the operator login on a trusted client and use TLS if the API is exposed beyond localhost.

## Verification

With Python 3.13, from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
cd backend
python -m pip install -r requirements-dev.txt
python -m pytest -q tests
```

The suite uses temporary SQLite and substitutes Redis at the service boundary. It exercises public registration, operator permissions, token purpose and one-time consumption, HTTP updates, and the WebSocket broadcast via FastAPI's test client. Use the Compose demo for a PostgreSQL and Redis smoke test.

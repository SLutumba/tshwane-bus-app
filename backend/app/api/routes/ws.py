from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from app.api.deps import access_user
from app.core.database import SessionLocal
from app.services import bus as bus_service

router = APIRouter()
stop_connections: dict[int, set[WebSocket]] = {}


class Location(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


def remove_stop_connection(stop_id: int, websocket: WebSocket) -> None:
    clients = stop_connections.get(stop_id)
    if clients is not None:
        clients.discard(websocket)
        if not clients:
            stop_connections.pop(stop_id, None)


def publish_location(token: str, bus_id: int, location: Location, stop_ids: tuple[int, ...]):
    with SessionLocal() as db:
        if access_user(db, token).role != "admin":
            raise HTTPException(403, "Not authorized")
        if not bus_service.update_location(db, bus_id, location.latitude, location.longitude):
            raise HTTPException(404, "Bus not found")
        return {
            stop_id: result
            for stop_id in stop_ids
            if (result := bus_service.get_nearest_bus_to_stop(db, stop_id)) is not None
        }


def publisher_allowed(token: str) -> bool:
    with SessionLocal() as db:
        return access_user(db, token).role == "admin"


@router.websocket("/ws/bus/{bus_id}")
async def bus_socket(websocket: WebSocket, bus_id: int):
    scheme, _, token = websocket.headers.get("authorization", "").partition(" ")
    try:
        if scheme.lower() != "bearer" or not await run_in_threadpool(publisher_allowed, token):
            await websocket.close(code=1008)
            return
    except HTTPException:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    try:
        while True:
            location = Location.model_validate(await websocket.receive_json())
            estimates = await run_in_threadpool(
                publish_location, token, bus_id, location, tuple(stop_connections)
            )
            for stop_id, result in estimates.items():
                for client in tuple(stop_connections.get(stop_id, ())):
                    try:
                        await client.send_json(result)
                    except (RuntimeError, WebSocketDisconnect):
                        remove_stop_connection(stop_id, client)
    except WebSocketDisconnect:
        pass
    except (ValidationError, ValueError):
        await websocket.close(code=1007)
    except HTTPException:
        await websocket.close(code=1008)


@router.websocket("/ws/stop/{stop_id}")
async def stop_socket(websocket: WebSocket, stop_id: int):
    await websocket.accept()
    stop_connections.setdefault(stop_id, set()).add(websocket)
    try:
        async for _ in websocket.iter_text():
            pass
    finally:
        remove_stop_connection(stop_id, websocket)

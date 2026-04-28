from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.bus import Bus
from app.services import bus as bus_service

import asyncio

router = APIRouter()

bus_connections = {} # bus_id -> list of clients
stop_connections = {} # stop_id -> clients


@router.websocket("/ws/bus/{bus_id}")
async def bus_socket(websocket: WebSocket, bus_id: int):
    await websocket.accept()
    print(f"🟢 Bus {bus_id} connected")

    db: Session = SessionLocal()

    if bus_id not in bus_connections:
        bus_connections[bus_id] = []

    bus_connections[bus_id].append(websocket)

    try:
        while True:
            data = await websocket.receive_json()
            print("📥 Received bus data:", data)
            lat = data.get("latitude")
            lon = data.get("longitude")

            bus = db.query(Bus).filter(Bus.id == bus_id).first()

            if bus:
                bus.latitude = lat
                bus.longitude = lon
                db.commit() # optimize later with batching/async db
            print("📡 Stop connections:", stop_connections)
            # Push ETA to all Stops
            for stop_id, clients in stop_connections.items():
                result = None
                try:
                    result = bus_service.get_nearest_bus_to_stop(db, stop_id)
                except Exception as e:
                    print(f"ETA error for stop {stop_id}:", e)

                if result:
                    dead_connections = []

                    for conn in clients:
                        try:
                            await conn.send_json(result)
                        except Exception as e:
                            print("❌ Send failed:", e)
                            dead_connections.append(conn)

                    # 🔥 REMOVE DEAD CLIENTS
                    for dead in dead_connections:
                        clients.remove(dead)

    except WebSocketDisconnect:
        bus_connections[bus_id].remove(websocket)
        db.close()

    
@router.websocket("/ws/stop/{stop_id}")
async def stop_socket(websocket: WebSocket, stop_id: int):
    await websocket.accept()

    if stop_id not in stop_connections:
        stop_connections[stop_id] = []

    stop_connections[stop_id].append(websocket)
    
    print(f"🟢 Connected to stop {stop_id}")

    try:
        while True:
            await asyncio.sleep(1000)  # 👈 just keep connection alive

    except WebSocketDisconnect:
        stop_connections[stop_id].remove(websocket)
        print(f"🔴 Disconnected from stop {stop_id}")
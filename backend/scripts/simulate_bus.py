import asyncio
import websockets
import json
from getpass import getpass

# Target stop
TARGET_LAT = -25.7479
TARGET_LON = 28.2293

async def simulate_bus():
    uri = "ws://localhost:8000/ws/bus/1"

    token = getpass("Admin access token: ")
    async with websockets.connect(uri, additional_headers={"Authorization": f"Bearer {token}"}) as websocket:
        lat = -25.80
        lon = 28.20

        while True:
            # Move toward target
            lat += (TARGET_LAT - lat) * 0.1
            lon += (TARGET_LON - lon) * 0.1

            data = {
                "bus_id": 1,
                "latitude": lat,
                "longitude": lon
            }

            await websocket.send(json.dumps(data))
            print("📡 Sent:", data)

            await asyncio.sleep(2)

asyncio.run(simulate_bus())
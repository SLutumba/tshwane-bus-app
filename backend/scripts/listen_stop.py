import asyncio
import websockets

async def listen():
    uri = "ws://localhost:8000/ws/stop/1"

    async with websockets.connect(uri, ping_interval=None) as websocket:
        while True:
            try:
                data = await websocket.recv()
                print("ETA Update:", data)
            except Exception as e:
                print("⚠️ Connection issue:", e)
                break

asyncio.run(listen())
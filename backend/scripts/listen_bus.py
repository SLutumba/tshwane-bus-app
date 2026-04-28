import asyncio
import websockets

async def listen():
    uri = "ws://localhost:8000/ws/bus/1"

    async with websockets.connect(uri) as websocket:
        while True:
            data = await websocket.recv()
            print("Received: ", data)

asyncio.run(listen())
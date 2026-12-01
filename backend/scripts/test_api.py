import os
from getpass import getpass
import requests
import time

BASE_URL = "http://localhost:8000"



class APIClient:
    def __init__(self):
        self.access_token = None
        self.refresh_token = None

    # 🔐 AUTH
    def login(self, email, password):
        res = requests.post(
            f"{BASE_URL}/users/login",
            json={"email": email, "password": password},
            timeout=10
        )
        res.raise_for_status()
        data = res.json()

        self.access_token = data["access_token"]
        self.refresh_token = data["refresh_token"]

        print("✅ Logged in")

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.access_token}"
        }

    # 🚌 CREATE STOP
    def create_stop(self, name, lat, lon):
        res = requests.post(
            f"{BASE_URL}/stops/create_stop",
            json={
                "name": name,
                "latitude": lat,
                "longitude": lon
            },
            headers=self._headers()
        )

        print("🚌 Stop:", res.json())
        return res.json()

    # 🛣️ CREATE ROUTE
    def create_route(self, name, stop_ids):
        res = requests.post(
            f"{BASE_URL}/routes/create_route",
            json={
                "name": name,
                "stop_ids": stop_ids
            },
            headers=self._headers()
        )

        print("🛣️ Route:", res.json())
        return res.json()

    # 🚍 CREATE BUS
    def create_bus(self, plate, route_id, lat, lon):
        res = requests.post(
            f"{BASE_URL}/buses/create_bus",
            json={
                "plate_number": plate,
                "route_id": route_id,
                "latitude": lat,
                "longitude": lon
            },
            headers=self._headers()
        )

        print("🚍 Bus:", res.json())
        return res.json()

    # 📍 GET ROUTES
    def get_routes(self):
        res = requests.get(
            f"{BASE_URL}/routes",
            headers=self._headers()
        )
        print("🛣️ Routes:", res.json())
        return res.json()

    # 🚍 GET BUSES
    def get_buses(self):
        res = requests.get(
            f"{BASE_URL}/buses/",
            headers=self._headers()
        )
        print("🚍 Buses:", res.json())
        return res.json()

    # 📍 NEAREST STOP
    def get_nearest_stop(self, lat, lon):
        res = requests.get(
            f"{BASE_URL}/stops/nearest",
            params={
                "lat": lat,
                "lon": lon
            },
            headers=self._headers()
        )

        print("📍 Nearest Stop:", res.json())
        return res.json()

    # 🚍 UPDATE BUS LOCATION
    def update_bus_location(self, bus_id, lat, lon):
        res = requests.put(
            f"{BASE_URL}/buses/{bus_id}/location",
            params={
                "lat": lat,
                "lon": lon
            },
            headers=self._headers()
        )

        print("📡 Bus Location Updated:", res.json())
        return res.json()

    # 🚍 NEXT BUS TO STOP
    def get_next_bus(self, stop_id):
        res = requests.get(
            f"{BASE_URL}/stops/{stop_id}/next-bus",
            headers=self._headers()
        )

        print("🚍 Next Bus:", res.json())
        return res.json()


# 🚀 RUN FLOW
if __name__ == "__main__":
    client = APIClient()

    # 🔐 Login
    client.login(os.environ["TSHWANE_DEMO_EMAIL"], getpass("Demo password: "))

    # 🧪 Example flow

    # Create stops (run once)
    # stop1 = client.create_stop("Hatfield", -25.7479, 28.2293)
    # stop2 = client.create_stop("Brooklyn", -25.7600, 28.2400)

    # Create route
    # route = client.create_route("Route A", [stop1["id"], stop2["id"]])

    # Create bus
    # client.create_bus("ABC123", route["id"], -25.80, 28.20)

    # Get data
    # client.get_routes()
    # client.get_buses()
    client.get_next_bus(1)

    # Update bus location
    # client.update_bus_location(1, -25.80, 28.20)

    # Get nearest stop
    #client.get_nearest_stop(-26.00, 29.00)

    # Get next bus for stop
    # while True:
        # client.get_next_bus(1)
        # time.sleep(2)
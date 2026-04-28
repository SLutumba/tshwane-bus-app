from fastapi import FastAPI
from app.core.database import engine
from app.core.base_class import Base
from app.api.routes import user, routes, stop, bus
from app.api.routes import ws
from sqlalchemy.exc import OperationalError

import time

app = FastAPI()

@app.on_event("startup")
def startup():
    max_retries = 5
    retry_delay = 2

    for i in range(max_retries):
        try:
            Base.metadata.create_all(bind=engine)
            print("✅ Database connected!")
            break
        except OperationalError:
            print(f"⏳ DB not ready... retrying ({i+1}/{max_retries})")
            time.sleep(retry_delay)
    else:
        print("❌ Could not connect to the database.")

app.include_router(user.router)
app.include_router(routes.router)
app.include_router(stop.router)
app.include_router(bus.router)
app.include_router(ws.router)
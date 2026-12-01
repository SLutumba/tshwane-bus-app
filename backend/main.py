import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError
from starlette.concurrency import run_in_threadpool

from app.api.routes import bus, routes, stop, user, ws
from app.core.base_class import Base
from app.core.database import engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        for attempt in range(5):
            try:
                await run_in_threadpool(Base.metadata.create_all, engine)
                break
            except OperationalError:
                if attempt == 4:
                    raise
                logger.warning("Database unavailable, retrying startup")
                await asyncio.sleep(2)
        yield
    finally:
        await run_in_threadpool(engine.dispose)


app = FastAPI(lifespan=lifespan)
app.include_router(user.router)
app.include_router(routes.router)
app.include_router(stop.router)
app.include_router(bus.router)
app.include_router(ws.router)

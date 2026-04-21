from sqlalchemy import Table, Column, ForeignKey, Integer
from app.core.base_class import Base

route_stops = Table(
    "route_stops",
    Base.metadata,
    Column("route_id", ForeignKey("routes.id"), primary_key=True),
    Column("stop_id", ForeignKey("stops.id"), primary_key=True),
    Column("position", Integer)
)
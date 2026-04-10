from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from app.core.base_class import Base
from app.models.route_stop import route_stops

class Stop(Base):
    __tablename__ = "stops"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    routes = relationship("Route", secondary=route_stops, back_populates="stops")
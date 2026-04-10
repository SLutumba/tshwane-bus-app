from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.base_class import Base
from app.models.route_stop import route_stops

class Route(Base):
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)

    stops = relationship("Stop", secondary=route_stops, back_populates="routes")
    buses = relationship("Bus", back_populates="route")
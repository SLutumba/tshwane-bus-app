from sqlalchemy import Column, Integer, String, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.core.base_class import Base

class Bus(Base):
    __tablename__ = "buses"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String, unique=True, nullable=False)

    route_id = Column(Integer, ForeignKey("routes.id"))
    route = relationship("Route", back_populates="buses")

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

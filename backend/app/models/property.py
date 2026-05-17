from geoalchemy2 import Geometry
from sqlalchemy import Column, Integer, String

from backend.app.core.database import Base


class PropertyModel(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=True)
    address = Column(String, nullable=False)
    deposit = Column(Integer, nullable=True)
    monthly_rent = Column(Integer, nullable=True)
    geom = Column(Geometry(geometry_type="POINT", srid=4326))

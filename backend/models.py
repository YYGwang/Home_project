from sqlalchemy import Column, Integer, String
from geoalchemy2 import Geometry
from database import Base  # 현재 폴더의 database.py를 참조

class PropertyModel(Base):
    __tablename__ = "properties"  # 테이블 이름

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    address = Column(String)
    deposit = Column(Integer)
    monthly_rent = Column(Integer)
    # PostGIS 공간 데이터 타입
    geom = Column(Geometry('POINT', srid=4326))

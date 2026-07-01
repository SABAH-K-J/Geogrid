from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
# The "Pro" library that handles spatial data
from geoalchemy2 import Geometry 

import os

# Connect to the PostGIS container
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://user:password@db/geogrid")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Driver(Base):
    __tablename__ = "drivers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    status = Column(String) # 'AVAILABLE', 'BUSY'
    
    # Stores location as a POINT(lng, lat)
    # SRID 4326 is the standard ID for GPS coordinates on Earth
    location = Column(Geometry('POINT', srid=4326))
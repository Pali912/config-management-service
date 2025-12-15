from sqlalchemy import Column, Integer, String
from database import Base

class Config(Base):
    __tablename__ = "configs"

    id = Column(Integer, primary_key=True, index=True)
    app_name = Column(String, index=True)
    environment = Column(String, index=True)
    version = Column(Integer)
    key = Column(String)
    value = Column(String)

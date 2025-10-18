from sqlalchemy import Column, Integer, String, DateTime
from .db import Base
from datetime import datetime

class Conversion(Base):
    __tablename__ = 'conversions'
    id = Column(Integer, primary_key=True, index=True)
    text = Column(String)
    voice = Column(String)
    language = Column(String)
    format = Column(String)
    file_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

from .db import SessionLocal
from .models import Conversion

class Repository:
    def __enter__(self):
        self.db = SessionLocal()
        return self
    def __exit__(self, exc_type, exc, tb):
        self.db.close()
    def add_conversion(self, **kwargs):
        conv = Conversion(**kwargs)
        self.db.add(conv)
        self.db.commit()
        self.db.refresh(conv)
        return conv
    def list_conversions(self, skip=0, limit=50):
        return self.db.query(Conversion).order_by(Conversion.id.desc()).offset(skip).limit(limit).all()

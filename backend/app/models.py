from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    author = Column(String, nullable=False)
    file_path = Column(String, nullable=False, unique=True)
    upload_date = Column(DateTime, default=datetime.utcnow)
    indexed = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<Document(id={self.id}, name='{self.name}', author='{self.author}')>"

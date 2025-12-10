from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class File(Base):
    """Модель файла """
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    original_name = Column(String, nullable=False, index=True)
    version = Column(Integer, nullable=False, default=1)
    path = Column(String, nullable=False, unique=True)
    file_size = Column(Integer, nullable=False)  # размер в байтах
    file_type = Column(String, nullable=False)  # расширение файла
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    uploaded_by = Column(Integer, nullable=False, default=1)  # заглушка user_id

    analyses = relationship("Analysis", back_populates="file", cascade="all, delete-orphan")


class Analysis(Base):
    """Модель результата AI-анализа"""
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False)
    analysis_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    file = relationship("File", back_populates="analyses")


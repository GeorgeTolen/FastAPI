from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class FileUploadResponse(BaseModel):
    """ответ при загрузке файла"""
    id: int
    original_name: str
    version: int
    path: str
    file_size: int
    file_type: str
    uploaded_at: datetime
    uploaded_by: int

    class Config:
        from_attributes = True


class FileListItem(BaseModel):
    """элемент списка файлов"""
    id: int
    original_name: str
    version: int
    uploaded_at: datetime
    file_size: int

    class Config:
        from_attributes = True


class AnalysisRequest(BaseModel):
    """запрос на анализ"""
    pass


class AnalysisResponse(BaseModel):
    """ответ с результатом анализа"""
    id: int
    file_id: int
    analysis_text: str
    created_at: datetime

    class Config:
        from_attributes = True


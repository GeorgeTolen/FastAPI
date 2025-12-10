from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import os

from database import get_db, init_db
from models import File, Analysis
from schemas import FileUploadResponse, FileListItem, AnalysisResponse
from services import (
    save_file_to_disk,
    get_file_size,
    get_file_type,
    create_analysis,
    get_latest_analysis
)

app = FastAPI(
    title="Document Storage Service",
    description="Cервис для хранения документов с версионированием и AI-анализом",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Инициализация БД при запуске приложения"""
    init_db()


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "message": "Document Storage Service API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /files/upload",
            "list": "GET /files",
            "analyze": "POST /files/{file_id}/analyze",
            "get_analysis": "GET /files/{file_id}/analysis"
        }
    }


@app.post("/files/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(),
    db: Session = Depends(get_db)
):
    """
    Загрузка файла с автоматической версионированием.
    
    Принимает файл любого формата (PDF, DOCX, PNG и т.д.),
    сохраняет его на диск и создает запись в БД.
    
    Важно: поле в форме должно называться "file"
    """
    try:
        if not file or not file.filename:
            raise HTTPException(status_code=400, detail="Файл не был загружен или имя файла не указано")

        file_content = await file.read()

        file_path, version = save_file_to_disk(
            file_content, 
            file.filename, 
            db
        )

        file_size = get_file_size(file_path)
        file_type = get_file_type(file.filename)
        
        db_file = File(
            original_name=file.filename,
            version=version,
            path=file_path,
            file_size=file_size,
            file_type=file_type,
            uploaded_by=1  # заглушка
        )
        
        db.add(db_file)
        db.commit()
        db.refresh(db_file)
        
        return FileUploadResponse.model_validate(db_file)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка при загрузке файла: {str(e)}")


@app.get("/files", response_model=List[FileListItem])
async def get_files(db: Session = Depends(get_db)):
    """
    Получение списка всех файлов.
    Возвращает:
    - id
    - original_name (имя файла)
    - version (версия)
    - uploaded_at (дата загрузки)
    - file_size (размер)
    """
    files = db.query(File).order_by(File.uploaded_at.desc()).all()
    return [FileListItem.model_validate(file) for file in files]


@app.post("/files/{file_id}/analyze", response_model=AnalysisResponse)
async def analyze_file(
    file_id: int,
    db: Session = Depends(get_db)
):
    """
    Запуск AI-анализа документа.
    Находит файл по id, собирает метаданные и выполняет анализ
    """
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail=f"Файл с id {file_id} не найден")
    
    try:
        analysis = create_analysis(db, file_id)
        return AnalysisResponse.model_validate(analysis)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка при анализе файла: {str(e)}")


@app.get("/files/{file_id}/analysis", response_model=AnalysisResponse)
async def get_file_analysis(
    file_id: int,
    db: Session = Depends(get_db)
):
    """
    Получение результата анализа для файла.
    Возвращает последний выполненный анализ для указанного файла.
    """
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail=f"Файл с id {file_id} не найден")

    analysis = get_latest_analysis(db, file_id)
    if not analysis:
        raise HTTPException(
            status_code=404, 
            detail=f"Анализ для файла с id {file_id} не найден. Выполните анализ сначала."
        )
    
    return AnalysisResponse.model_validate(analysis)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

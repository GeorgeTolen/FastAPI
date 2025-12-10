import os
import shutil
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models import File, Analysis
from datetime import datetime


# Создаем директорию для хранения файлов
STORAGE_DIR = Path("./storage")
STORAGE_DIR.mkdir(exist_ok=True)


def save_file_to_disk(file_content: bytes, original_filename: str, db: Session) -> tuple[str, int]:
    """
    Сохраняет файл на диск с версионированием.
    """
    name_parts = original_filename.rsplit('.', 1)
    if len(name_parts) == 2:
        base_name, extension = name_parts
        extension = '.' + extension
    else:
        base_name = original_filename
        extension = ''

    existing_files = db.query(File).filter(
        File.original_name == original_filename
    ).order_by(File.version.desc()).all()

    if existing_files:
        next_version = existing_files[0].version + 1
    else:
        next_version = 1

    versioned_filename = f"{base_name}_v{next_version}{extension}"
    file_path = STORAGE_DIR / versioned_filename


    with open(file_path, 'wb') as f:
        f.write(file_content)

    return str(file_path), next_version


def get_file_size(file_path: str) -> int:
    """Получает размер файла в байтах"""
    return os.path.getsize(file_path)


def get_file_type(filename: str) -> str:
    """Получает расширение файла"""
    return Path(filename).suffix.lower().lstrip('.')


def analyze_file_mock(file: File) -> str:
    """
    Mock-функция для AI-анализа файла.
    """
    file_size_kb = file.file_size / 1024
    file_type = file.file_type

    if file_size_kb < 100:
        size_comment = "Файл относительно небольшой"
    elif file_size_kb < 1000:
        size_comment = "Файл среднего размера"
    else:
        size_comment = "Файл достаточно большой"

    if file.version == 1:
        version_comment = "Это первая версия файла."
    elif file.version <= 3:
        version_comment = "Файл имеет несколько версий, изменения выглядят умеренными."
    else:
        version_comment = "Файл имеет много версий, возможно, требуются значительные изменения."

    analysis_text = (
        f"{size_comment} ({file_size_kb:.2f} КБ). "
        f"Тип файла: {file_type.upper()}. "
        f"Версия: {file.version}. "
        f"{version_comment}"
    )

    return analysis_text


def create_analysis(db: Session, file_id: int) -> Analysis:
    """Создает анализ для файла"""
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise ValueError(f"File with id {file_id} not found")

    analysis_text = analyze_file_mock(file)

    analysis = Analysis(
        file_id=file_id,
        analysis_text=analysis_text,
        created_at=datetime.utcnow()
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return analysis


def get_latest_analysis(db: Session, file_id: int) -> Optional[Analysis]:
    """Получает последний анализ для файла"""
    return db.query(Analysis).filter(
        Analysis.file_id == file_id
    ).order_by(Analysis.created_at.desc()).first()


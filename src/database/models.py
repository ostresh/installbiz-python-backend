"""
Модели базы данных для сервиса скачивания файлов.

Содержит две основные таблицы:
- DownloadTask: статус и прогресс фоновых задач скачивания
- File: информация о скачанных файлах и их содержимое
"""

from sqlalchemy import Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.sql import func
import enum

from src.database.base import Base


class TaskStatus(str, enum.Enum):
    """
    Статусы задачи скачивания.
    
    PENDING - задача поставлена в очередь
    DOWNLOADING - процесс скачивания идет
    SUCCESS - успешно завершено
    FAILED - завершено с ошибкой
    """
    PENDING = "pending"
    DOWNLOADING = "downloading"
    SUCCESS = "success"
    FAILED = "failed"


class DownloadTask(Base):
    """
    Модель фоновой задачи скачивания
    """
    __tablename__ = "download_tasks"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, index=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    finished_at = Column(DateTime(timezone=True), nullable=True)
    
    total_files = Column(Integer, default=0)
    downloaded_files = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)


class File(Base):
    """
    Модель скачанного файла
    """
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    downloaded_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    content = Column(Text, nullable=True)
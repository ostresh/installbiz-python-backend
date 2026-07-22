from typing import List, Optional
from pydantic import BaseModel


class StatsRequest(BaseModel):
    """
    Запрос на расчет статистики по цифрам в файлах
    """
    file_names: List[str]

class StartDownloadResponse(BaseModel):
    """
    Ответ на запуск процесса скачивания
    """
    task_id: int
    message: str


class ProgressResponse(BaseModel):
    """
    Ответ с информацией о прогрессе задачи скачивания
    """
    task_id: int
    status: str
    started_at: Optional[str]
    finished_at: Optional[str]
    total_files: int
    downloaded_files: int
    error_message: Optional[str]


class FileItem(BaseModel):
    """
    Элемент списка скачанных файлов
    """
    id: int
    name: str
    downloaded_at: str


class FilesListResponse(BaseModel):
    """
    Ответ со списком файлов и информацией о пагинации
    """
    items: List[FileItem]
    total: int
    page: int
    page_size: int


class StatsResponse(BaseModel):
    """
    Ответ со статистикой по цифрам в выбранных файлах.
    """
    total: dict
    by_file: dict
from datetime import datetime

from sqlalchemy.exc import IntegrityError

from src.utils.redis_client import update_task_progress
from src.tasks.celery_app import celery_app
from src.client import ExternalAPIClient
from src.config import settings
from src.database import SyncSessionLocal, File, DownloadTask, TaskStatus


@celery_app.task(bind=True, name="download_all_files")
def download_all_files_task(self, task_id: int) -> dict:
    """
    Фоновая задача скачивания всех файлов из каталога
    Цикл продолжается пока api не вернет пустой список имен
    Прогресс обновляется в бд после каждой итерации
    """
    client = ExternalAPIClient(settings.EXTERNAL_API_URL)
    downloaded_count = 0
    total_count = 0
    
    _update_task_status(task_id, TaskStatus.DOWNLOADING)
    
    try:
        while True:
            names = client.get_names()
            
            if not names:
                break
            
            total_count += len(names)
            
            files_content = client.download_files(names)
            
            _save_files_to_db(files_content, task_id)
            client.mark_downloaded(list(files_content.keys()))
            
            downloaded_count += len(files_content)
            
            _update_task_progress(task_id, total_count, downloaded_count)
            
            print(f"[Task {task_id}] Прогресс: {downloaded_count}/{total_count} файлов")
        
        _update_task_status(task_id, TaskStatus.SUCCESS)
        return {"status": "success", "downloaded": downloaded_count, "error": None}
    
    except Exception as e:
        error_message = f"{type(e).__name__}: {str(e)}"
        _update_task_status(task_id, TaskStatus.FAILED, error_message)
        print(f"[Task {task_id}] Ошибка: {error_message}")
        return {"status": "failed", "downloaded": downloaded_count, "error": error_message}


def _update_task_status(task_id: int, status: TaskStatus, error_message: str = None) -> None:
    """
    Обновляет статус задачи в БД
    """
    with SyncSessionLocal() as session:
        task = session.get(DownloadTask, task_id)
        if task:
            task.status = status
            if status == TaskStatus.SUCCESS or status == TaskStatus.FAILED:
                task.finished_at = datetime.utcnow()
            if error_message:
                task.error_message = error_message
            session.commit()
            
            update_task_progress(
                task_id,
                status.value,
                task.total_files,
                task.downloaded_files
            )


def _update_task_progress(task_id: int, total: int, downloaded: int) -> None:
    """
    Обновляет счетчики прогресса задачи в БД.
    """
    with SyncSessionLocal() as session:
        task = session.get(DownloadTask, task_id)
        if task:
            task.total_files = total
            task.downloaded_files = downloaded
            session.commit()
            
            update_task_progress(
                task_id,
                task.status.value,
                total,
                downloaded
            )


def _save_files_to_db(files_content: dict, task_id: int) -> None:
    """
    Сохраняет содержимое файлов в таблицу file
    """
    with SyncSessionLocal() as session:
        
        files = [
            File(name=name, content=content)
            for name, content in files_content.items()
        ]
        
        
        session.add_all(files)
        
        try:
            session.commit()
        except IntegrityError:
            
            session.rollback()
            
            for file in files:
                session.add(file)
                try:
                    session.commit()
                except IntegrityError:
                    
                    session.rollback()
                    continue
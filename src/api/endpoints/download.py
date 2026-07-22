from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.utils.redis_client import get_task_progress, update_task_progress
from src.database import get_async_session, DownloadTask, TaskStatus
from src.tasks import download_all_files_task
from src.api.schemas import StartDownloadResponse, ProgressResponse


router = APIRouter()


@router.post("/start-download", response_model=StartDownloadResponse)
async def start_download(session: AsyncSession = Depends(get_async_session)):
    """
    Запускает фоновый процесс скачивания всех файлов из каталога
    Создает запись downloadtask в бд и отправляет задачу в celery
    """
    
    task = DownloadTask(status=TaskStatus.PENDING)
    session.add(task)
    await session.commit()
    await session.refresh(task)
    
    update_task_progress(task.id, TaskStatus.PENDING.value, 0, 0)
    
    download_all_files_task.delay(task.id)
    
    return {
        "task_id": task.id,
        "message": "Задача поставлена в очередь"
    }


@router.get("/progress/{task_id}", response_model=ProgressResponse)
async def get_progress(task_id: int, session: AsyncSession = Depends(get_async_session)):
    """
    Возвращает текущий прогресс задачи скачивания
    """
    redis_data = get_task_progress(task_id)
    
    if redis_data:
        
        task = await session.get(DownloadTask, task_id)
        return {
            "task_id": task.id,
            "status": redis_data["status"],
            "started_at": task.started_at.isoformat() if task.started_at else None,
            "finished_at": task.finished_at.isoformat() if task.finished_at else None,
            "total_files": redis_data["total_files"],
            "downloaded_files": redis_data["downloaded_files"],
            "error_message": task.error_message
        }
    
    task = await session.get(DownloadTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    return {
        "task_id": task.id,
        "status": task.status.value,
        "started_at": task.started_at.isoformat() if task.started_at else None,
        "finished_at": task.finished_at.isoformat() if task.finished_at else None,
        "total_files": task.total_files,
        "downloaded_files": task.downloaded_files,
        "error_message": task.error_message
    }
import redis
from typing import Optional, Dict

from src.config import settings


redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True
)


def update_task_progress(task_id: int, status: str, total_files: int, downloaded_files: int) -> None:
    """
    Обновляет прогресс задачи в Redis
    """
    key = f"task:{task_id}"
    data = {
        "status": status,
        "total_files": total_files,
        "downloaded_files": downloaded_files
    }
    redis_client.hset(key, mapping=data)
    redis_client.expire(key, 3600)


def get_task_progress(task_id: int) -> Optional[Dict]:
    """
    Получает прогресс задачи из Redis
    """
    key = f"task:{task_id}"
    data = redis_client.hgetall(key)
    
    if not data:
        return None
    
    return {
        "status": data.get("status"),
        "total_files": int(data.get("total_files", 0)),
        "downloaded_files": int(data.get("downloaded_files", 0))
    }
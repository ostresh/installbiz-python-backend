from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_async_session, SyncSessionLocal
from src.services.stats import calculate_statistics
from src.api.schemas import StatsRequest, StatsResponse


router = APIRouter()


@router.post("/calculate-stats", response_model=StatsResponse)
async def calculate_stats(
    request: StatsRequest,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Рассчитывает статистику по цифрам в выбранных файлах.
    """
    try:
        with SyncSessionLocal() as sync_session:
            stats = calculate_statistics(sync_session, request.file_names)
        return stats
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
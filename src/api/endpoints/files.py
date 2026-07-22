from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func

from src.database import get_async_session, File
from src.api.schemas import FilesListResponse


router = APIRouter()


@router.get("/files", response_model=FilesListResponse)
async def get_files(
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=10000, description="Размер страницы"),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Возвращает список скачанных файлов с пагинацией
    """
    
    total_result = await session.execute(func.count(File.id))
    total = total_result.scalar()
    
    
    offset = (page - 1) * page_size
    result = await session.execute(
        File.__table__.select()
        .order_by(File.downloaded_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    files = result.fetchall()
    
    return {
        "items": [
            {
                "id": f.id,
                "name": f.name,
                "downloaded_at": f.downloaded_at.isoformat()
            }
            for f in files
        ],
        "total": total,
        "page": page,
        "page_size": page_size
    }
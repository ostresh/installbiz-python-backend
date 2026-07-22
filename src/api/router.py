from fastapi import APIRouter

from src.api.endpoints import download, files, stats


router = APIRouter()

router.include_router(download.router, prefix="/api", tags=["download"])
router.include_router(files.router, prefix="/api", tags=["files"])
router.include_router(stats.router, prefix="/api", tags=["stats"])
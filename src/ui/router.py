from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")


ui_router = APIRouter()


@ui_router.get("/download")
async def download_page(request: Request):
    """
    Страница скачивания с кнопкой запуска и прогрессом
    """
    return templates.TemplateResponse(request, "download.html")


@ui_router.get("/files")
async def files_page(request: Request):
    """
    Страница скачанных файлов с пагинацией и выбором
    """
    return templates.TemplateResponse(request, "files.html")
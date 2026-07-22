from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager

from src.database import async_engine, Base
from src.api import router
from src.ui import ui_router

STATIC_DIR = Path(__file__).resolve().parent / "ui" / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Контекстный менеджер для startup, shutdown логики
    """
    
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield  
    
    
    await async_engine.dispose()


app = FastAPI(
    title="file downloader",
    lifespan=lifespan
)


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(router)

app.include_router(ui_router)


@app.get("/")
async def root():
    """
    Рут эндпоинт
    """
    return RedirectResponse(url="/download")
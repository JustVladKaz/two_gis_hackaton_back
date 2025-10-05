# app/core/lifespan.py

from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.infrastructure.repositories import InMemoryPolygonRepository

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управляет жизненным циклом приложения:
    - Создает и загружает репозиторий при старте.
    - Сохраняет экземпляр репозитория в app.state.
    """
    # Создаем экземпляр репозитория
    polygon_repo = InMemoryPolygonRepository()
    # Загружаем данные
    polygon_repo.load_data()
    
    # Сохраняем в состояние приложения
    app.state.polygon_repo = polygon_repo
    
    yield
    
    # Очистка при выключении
    app.state.polygon_repo = None

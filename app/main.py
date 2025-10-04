import logging
from fastapi import FastAPI

from app.core.lifespan import lifespan
from app.api.endpoints import polygons, categories

# Настройка логирования до инициализации приложения
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = FastAPI(
    title="Hexagon-based Geographical Metrics API",
    description="Анализ гео-метрик по гексагональной сетке",
    version="1.0.0", # Major version bump after refactoring
    lifespan=lifespan
)

# Подключаем роутеры
app.include_router(polygons.router, tags=["Polygons"])
app.include_router(categories.router, tags=["Categories"])

@app.get("/")
async def root():
    """Корневой эндпоинт с приветствием."""
    return {"message": "Welcome to the Geo-Metrics API. See /docs for documentation."}

# Для запуска: uvicorn app.main:app --reload
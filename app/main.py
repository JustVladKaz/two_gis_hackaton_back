# app/main.py

import logging
from fastapi import FastAPI

from app.core.lifespan import lifespan
from app.api.endpoints import polygons, categories

# Настройка логирования до инициализации приложения
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = FastAPI(
    title="Geo-Metrics API (Clean Architecture)",
    description="Анализ гео-метрик по гексагональной сетке с использованием принципов чистой архитектуры.",
    version="2.0.0",
    lifespan=lifespan
)

# Подключаем роутеры из папки /api/endpoints
app.include_router(polygons.router)
app.include_router(categories.router)

@app.get("/", tags=["Root"])
async def root():
    """Корневой эндпоинт с приветствием."""
    return {"message": "Welcome to the Geo-Metrics API. See /docs for documentation."}

# Для запуска: uvicorn app.main:app --reload

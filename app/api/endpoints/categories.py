# app/api/endpoints/categories.py

from fastapi import APIRouter
from typing import Dict

from app.core.settings import settings

router = APIRouter()

@router.get("/categories", response_model=Dict[str, str], tags=["Categories"])
async def get_categories():
    """
    Возвращает словарь всех доступных категорий для выбора,
    где ключ - машиночитаемое имя, а значение - человекочитаемое.
    """
    return settings.categories

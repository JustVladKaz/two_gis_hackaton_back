# app/api/endpoints/categories.py

from fastapi import APIRouter
from typing import List

from app.core.config import CATEGORIES

router = APIRouter()

@router.get("/categories", response_model=List[str])
async def get_categories():
    """Возвращает список всех доступных категорий для выбора."""
    return list(CATEGORIES.keys())

# app/api/schemas.py

from pydantic import BaseModel
from typing import List

# --- Схемы для входящих данных ---

class UserChoice(BaseModel):
    """Схема для предпочтений пользователя, принимаемая эндпоинтом."""
    cafe_restaurants: int = 0
    groceries: int = 0
    transport_metro: int = 0
    parkings: int = 0
    parks: int = 0
    schools_kindergartens: int = 0
    health_pharmacies: int = 0
    night_life: int = 0
    sport: int = 0

# --- Схемы для исходящих данных ---

class PolygonScoreResponse(BaseModel):
    """Схема для одного полигона в ответе API."""
    wkt: str
    score: float

class PaginatedPolygonResponse(BaseModel):
    """Схема для пагинированного ответа с полигонами."""
    total_items: int
    total_pages: int
    current_page: int
    page_size: int
    items: List[PolygonScoreResponse]
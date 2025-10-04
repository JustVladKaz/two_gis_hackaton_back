# app/api/schemas.py

from pydantic import BaseModel
from typing import List

class UserChoice(BaseModel):
    cafe_restaurants: int = 0
    groceries: int = 0
    transport_metro: int = 0
    parkings: int = 0
    parks: int = 0
    schools_kindergartens: int = 0
    health_pharmacies: int = 0
    night_life: int = 0
    sport: int = 0

class PolygonScore(BaseModel):
    wkt_latlon: str
    score: float

class PaginatedPolygonResponse(BaseModel):
    total_items: int
    total_pages: int
    current_page: int
    page_size: int
    items: List[PolygonScore]

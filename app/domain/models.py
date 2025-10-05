# app/domain/models.py

from pydantic import BaseModel

class Polygon(BaseModel):
    """
    Основная бизнес-сущность: полигон с явным набором метрик.
    """
    wkt: str
    score: float = 0.0

    # Метрики как явные поля для строгой типизации и ясности
    cafe_restaurants: float = 0.0
    groceries: float = 0.0
    transport_metro: float = 0.0
    parkings: float = 0.0
    parks: float = 0.0
    schools_kindergartens: float = 0.0
    health_pharmacies: float = 0.0
    night_life: float = 0.0
    sport: float = 0.0
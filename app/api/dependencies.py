# app/api/dependencies.py

from fastapi import Request, Depends

from app.infrastructure.repositories import PolygonRepository
from app.use_cases.rank_polygons import RankPolygonsUseCase


def get_polygon_repository(request: Request) -> PolygonRepository:
    """
    Возвращает экземпляр репозитория полигонов из состояния приложения.
    """
    return request.app.state.polygon_repo


def get_rank_polygons_use_case(repo: PolygonRepository = Depends(get_polygon_repository)) -> RankPolygonsUseCase:
    """
    Создает и возвращает экземпляр use case для ранжирования полигонов.
    """
    return RankPolygonsUseCase(polygon_repo=repo)
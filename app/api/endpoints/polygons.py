# app/api/endpoints/polygons.py

import math
from fastapi import APIRouter, Query, Depends
from typing import List

from app.api.schemas import UserChoice, PaginatedPolygonResponse, PolygonScoreResponse
from app.use_cases.rank_polygons import RankPolygonsUseCase
from app.api.dependencies import get_rank_polygons_use_case
from app.domain.models import Polygon

router = APIRouter()

@router.post("/rank_polygons/", response_model=PaginatedPolygonResponse, tags=["Polygons"])
async def rank_polygons(
    user_choice: UserChoice,
    use_case: RankPolygonsUseCase = Depends(get_rank_polygons_use_case),
    page: int = Query(1, description="Номер страницы", ge=1),
    size: int = Query(100, description="Количество элементов на странице", ge=1, le=100)
):
    """
    Ранжирует полигоны на основе пользовательских предпочтений.
    """
    # 1. Делегируем всю бизнес-логику в use case
    ranked_polygons: List[Polygon] = use_case.execute(user_choice)

    # 2. Выполняем пагинацию и преобразование в DTO для ответа
    total_items = len(ranked_polygons)
    total_pages = math.ceil(total_items / size)
    
    start_index = (page - 1) * size
    end_index = start_index + size
    paginated_polygons = ranked_polygons[start_index:end_index]

    # 3. Собираем финальный ответ
    return PaginatedPolygonResponse(
        total_items=total_items,
        total_pages=total_pages,
        current_page=page,
        page_size=size,
        items=[
            PolygonScoreResponse(wkt=p.wkt, score=p.score) for p in paginated_polygons
        ]
    )

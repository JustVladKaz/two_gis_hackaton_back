# app/api/endpoints/polygons.py

import math
import pandas as pd
from fastapi import APIRouter, Query, HTTPException, Request

from app.api.schemas import UserChoice, PaginatedPolygonResponse
from app.services.scoring import score_tiles

router = APIRouter()

@router.post("/rank_polygons/", response_model=PaginatedPolygonResponse)
async def rank_polygons(
    request: Request, # Добавляем объект Request для доступа к app.state
    user_choice: UserChoice,
    page: int = Query(1, description="Номер страницы", ge=1),
    size: int = Query(100, description="Количество элементов на странице", ge=1, le=100)
):
    """
    Ранжирует полигоны на основе пользовательских предпочтений и возвращает пагинированный результат.
    """
    # Получаем DataFrame из состояния приложения
    hex_grid_data = request.app.state.hex_grid_data
    
    if hex_grid_data is None or hex_grid_data.empty:
        raise HTTPException(
            status_code=503, 
            detail="Service Unavailable: Polygon data is not loaded. Check server logs."
        )

    user_df = pd.DataFrame([user_choice.dict()])
    ranked_polygons = score_tiles(user_df, hex_grid_data)

    total_items = len(ranked_polygons)
    if total_items == 0:
        return {
            "total_items": 0,
            "total_pages": 0,
            "current_page": page,
            "page_size": size,
            "items": []
        }
        
    total_pages = math.ceil(total_items / size)

    start_index = (page - 1) * size
    end_index = start_index + size
    paginated_items = ranked_polygons.iloc[start_index:end_index]

    return {
        "total_items": total_items,
        "total_pages": total_pages,
        "current_page": page,
        "page_size": size,
        "items": paginated_items.to_dict(orient='records')
    }
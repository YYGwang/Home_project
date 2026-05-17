from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.timespace import SearchRequest, SearchResponse
from backend.app.services.timespace import search_properties_by_commute_time

router = APIRouter(prefix="/search", tags=["timespace"])


@router.post("/timespace", response_model=SearchResponse)
async def search_timespace(
    request: SearchRequest,
    db: Session = Depends(get_db),
) -> SearchResponse:
    return await search_properties_by_commute_time(db=db, request=request)

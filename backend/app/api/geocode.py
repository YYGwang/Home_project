from fastapi import APIRouter, Query

from backend.app.schemas.geocode import GeocodeResponse
from backend.app.services.geocode import geocode_address

router = APIRouter(prefix="/geocode", tags=["geocode"])


@router.get("", response_model=GeocodeResponse)
async def geocode(query: str = Query(..., min_length=2)) -> GeocodeResponse:
    return await geocode_address(query)

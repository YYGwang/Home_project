from fastapi import APIRouter

from backend.app.api.geocode import router as geocode_router
from backend.app.api.timespace import router as timespace_router

api_router = APIRouter()
api_router.include_router(geocode_router)
api_router.include_router(timespace_router)

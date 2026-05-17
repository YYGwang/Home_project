from pydantic import BaseModel

from backend.app.schemas.timespace import Location


class GeocodeResponse(BaseModel):
    query: str
    location: Location
    road_address: str | None = None
    jibun_address: str | None = None

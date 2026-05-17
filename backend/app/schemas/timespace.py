from pydantic import BaseModel, Field


class Location(BaseModel):
    lat: float
    lng: float


class SearchRequest(BaseModel):
    destination: Location | None = None
    target_location: Location | None = None
    radius_km: float = Field(default=3.0, gt=0)
    max_time_minutes: int | None = Field(default=None, gt=0)
    limit: int = Field(default=10, gt=0, le=100)

    @property
    def resolved_destination(self) -> Location:
        destination = self.destination or self.target_location
        if destination is None:
            raise ValueError("destination 또는 target_location이 필요합니다.")
        return destination


class PropertyResult(BaseModel):
    id: int
    name: str | None = None
    address: str | None = None
    deposit: int | None = None
    monthly_rent: int | None = None
    lng: float
    lat: float
    straight_distance_m: float
    duration: int | None = None
    unit: str | None = None
    travel_mode: str | None = None
    error: str | None = None


class SearchResponse(BaseModel):
    target_location: Location
    found_in_db: int
    results: list[PropertyResult]
    message: str | None = None

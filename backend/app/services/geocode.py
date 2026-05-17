import httpx
from fastapi import HTTPException

from backend.app.core.config import get_settings
from backend.app.schemas.geocode import GeocodeResponse
from backend.app.schemas.timespace import Location

NAVER_GEOCODE_URL = "https://maps.apigw.ntruss.com/map-geocode/v2/geocode"


async def geocode_address(query: str) -> GeocodeResponse:
    settings = get_settings()
    if not settings.naver_client_id or not settings.naver_client_secret:
        raise HTTPException(
            status_code=500,
            detail="NAVER_CLIENT_ID 또는 NAVER_CLIENT_SECRET이 .env에 없습니다.",
        )

    headers = {
        "X-NCP-APIGW-API-KEY-ID": settings.naver_client_id,
        "X-NCP-APIGW-API-KEY": settings.naver_client_secret,
        "Accept": "application/json",
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                NAVER_GEOCODE_URL,
                headers=headers,
                params={"query": query},
                timeout=5.0,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"네이버 Geocoding API 오류: {exc.response.text}",
            ) from exc
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"네이버 Geocoding API 요청 실패: {exc}",
            ) from exc

    data = response.json()
    addresses = data.get("addresses") or []
    if not addresses:
        raise HTTPException(status_code=404, detail="주소 검색 결과가 없습니다.")

    first = addresses[0]
    return GeocodeResponse(
        query=query,
        location=Location(lat=float(first["y"]), lng=float(first["x"])),
        road_address=first.get("roadAddress") or None,
        jibun_address=first.get("jibunAddress") or None,
    )

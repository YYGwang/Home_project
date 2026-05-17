import httpx

from backend.app.core.config import get_settings
from backend.app.schemas.timespace import Location

ODSAY_URL = "https://api.odsay.com/v1/api/searchPubTransPathT"
WALKING_METERS_PER_MINUTE = 80


def estimate_walking_minutes(distance_meters: float) -> int:
    return max(1, round(distance_meters / WALKING_METERS_PER_MINUTE))


async def get_commute_time(
    client: httpx.AsyncClient,
    property_item: dict,
    destination: Location,
) -> dict:
    settings = get_settings()
    if not settings.odsay_api_key:
        return {
            **property_item,
            "duration": estimate_walking_minutes(property_item["straight_distance_m"]),
            "unit": "분",
            "travel_mode": "도보 추정",
            "error": "ODSAY_API_KEY가 설정되지 않아 도보 시간을 추정했습니다.",
        }

    params = {
        "apiKey": settings.odsay_api_key,
        "SX": property_item["lng"],
        "SY": property_item["lat"],
        "EX": destination.lng,
        "EY": destination.lat,
    }

    try:
        response = await client.get(ODSAY_URL, params=params, timeout=5.0)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            return {
                **property_item,
                "duration": estimate_walking_minutes(property_item["straight_distance_m"]),
                "unit": "분",
                "travel_mode": "도보 추정",
                "error": data["error"].get("msg", "대중교통 경로를 찾지 못했습니다."),
            }

        duration = data["result"]["path"][0]["info"]["totalTime"]
        return {
            **property_item,
            "duration": duration,
            "unit": "분",
            "travel_mode": "대중교통",
        }

    except Exception as exc:
        return {
            **property_item,
            "duration": estimate_walking_minutes(property_item["straight_distance_m"]),
            "unit": "분",
            "travel_mode": "도보 추정",
            "error": str(exc),
        }

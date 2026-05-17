import asyncio

import httpx
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.schemas.timespace import SearchRequest, SearchResponse
from backend.app.services.odsay import get_commute_time


def _row_to_property(row) -> dict:
    return {
        "id": row.id,
        "name": row.name,
        "address": row.address,
        "deposit": row.deposit,
        "monthly_rent": row.monthly_rent,
        "lng": row.lng,
        "lat": row.lat,
        "straight_distance_m": round(row.distance_m, 1),
    }


async def search_properties_by_commute_time(
    db: Session,
    request: SearchRequest,
) -> SearchResponse:
    try:
        destination = request.resolved_destination
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    radius_meters = request.radius_km * 1000
    query = text(
        """
        SELECT id, name, address, deposit, monthly_rent,
               ST_X(geom) as lng, ST_Y(geom) as lat,
               ST_Distance(
                   geom::geography,
                   ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography
               ) as distance_m
        FROM properties
        WHERE ST_DWithin(
            geom::geography,
            ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography,
            :radius
        )
        ORDER BY distance_m ASC
        LIMIT :limit
        """
    )

    db_results = db.execute(
        query,
        {
            "lng": destination.lng,
            "lat": destination.lat,
            "radius": radius_meters,
            "limit": request.limit,
        },
    ).fetchall()

    if not db_results:
        return SearchResponse(
            target_location=destination,
            found_in_db=0,
            results=[],
            message=f"반경 {request.radius_km}km 이내에 매물이 없습니다.",
        )

    properties = [_row_to_property(row) for row in db_results]

    async with httpx.AsyncClient() as client:
        tasks = [get_commute_time(client, item, destination) for item in properties]
        results = await asyncio.gather(*tasks)

    if request.max_time_minutes is not None:
        results = [
            item
            for item in results
            if item.get("duration") is not None
            and item["duration"] <= request.max_time_minutes
        ]

    results.sort(
        key=lambda item: (
            item.get("duration") is None,
            item.get("duration") or 10**9,
            item["straight_distance_m"],
        )
    )

    return SearchResponse(
        target_location=destination,
        found_in_db=len(properties),
        results=results,
    )

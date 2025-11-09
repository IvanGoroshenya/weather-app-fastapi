from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from app.database import get_session
from app.models import WeatherQuery
from datetime import datetime
from fastapi.responses import StreamingResponse
import csv
from io import StringIO

router = APIRouter(prefix="/history", tags=["History"])

@router.get("")
async def get_history(
    session: AsyncSession = Depends(get_session),
    city: str = Query(None, description="Часть названия города (case-insensitive)"),
    date_from: str = Query(None, description="Формат: YYYY-MM-DD"),
    date_to: str = Query(None, description="Формат: YYYY-MM-DD"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100)
):
    stmt = select(WeatherQuery)

    if city:
        stmt = stmt.where(WeatherQuery.city.ilike(f"%{city}%"))
    if date_from:
        stmt = stmt.where(WeatherQuery.timestamp >= datetime.fromisoformat(date_from))
    if date_to:
        stmt = stmt.where(WeatherQuery.timestamp <= datetime.fromisoformat(date_to))

    total = await session.scalar(select(func.count()).select_from(stmt.subquery()))
    offset = (page - 1) * size
    stmt = stmt.offset(offset).limit(size)

    result = await session.execute(stmt)
    items = result.scalars().all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size
    }

@router.get("/export")
async def export_history(
    session: AsyncSession = Depends(get_session),
    city: str = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None)
):
    stmt = select(WeatherQuery)

    if city:
        stmt = stmt.where(WeatherQuery.city.ilike(f"%{city}%"))
    if date_from:
        stmt = stmt.where(WeatherQuery.timestamp >= datetime.fromisoformat(date_from))
    if date_to:
        stmt = stmt.where(WeatherQuery.timestamp <= datetime.fromisoformat(date_to))

    result = await session.execute(stmt)
    items = result.scalars().all()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "City", "Temp", "Desc", "Unit", "Time", "Cached", "IP"])
    for item in items:
        writer.writerow([
            item.id, item.city, item.temperature, item.description,
            item.unit, item.timestamp.isoformat(), item.served_from_cache, item.client_ip
        ])
    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=weather_history.csv"}
    )
from fastapi import APIRouter, Query, HTTPException, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.cache import get_cached_weather, set_cached_weather
from app.weather_service import fetch_weather_from_api  # noqa
from app.database import get_session
from app.rate_limiter import is_rate_limited, record_request
from app.models import WeatherQuery

router = APIRouter(prefix="/weather", tags=["Weather"])
print("✅ Роутер /weather загружен!")

@router.get("")
async def get_weather(
    request: Request,
    city: str = Query(..., min_length=1),
    unit: str = Query("C", regex="^(C|F)$"),
    session: AsyncSession = Depends(get_session)
):
    client_ip = request.client.host or "unknown"

    if await is_rate_limited(client_ip):
        raise HTTPException(status_code=429, detail="Too many requests")

    cached_data = get_cached_weather(city)
    if cached_data:
        new_query = WeatherQuery(
            city=city,
            temperature=cached_data["temperature"],
            description=cached_data["description"],
            unit=unit,
            served_from_cache=True,
            client_ip=client_ip
        )
        session.add(new_query)
        await session.commit()
        await session.refresh(new_query)

        await record_request(client_ip)
        return {
            "city": city,
            "temperature": cached_data["temperature"],
            "description": cached_data["description"],
            "unit": "°C" if unit == "C" else "°F",
            "served_from_cache": True
        }

    try:
        weather_data = await fetch_weather_from_api(city, unit)
        set_cached_weather(city, weather_data)

        new_query = WeatherQuery(
            city=city,
            temperature=weather_data["temperature"],
            description=weather_data["description"],
            unit=unit,
            served_from_cache=False,
            client_ip=client_ip
        )
        session.add(new_query)
        await session.commit()
        await session.refresh(new_query)

        await record_request(client_ip)
        return {
            "city": city,
            "temperature": weather_data["temperature"],
            "description": weather_data["description"],
            "unit": "°C" if unit == "C" else "°F",
            "served_from_cache": False
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=f"Ошибка получения погоды: {str(e)}")
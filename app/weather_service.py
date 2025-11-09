import os
import httpx
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

async def fetch_weather_from_api(city: str, unit: str = "C"):
    if not OPENWEATHER_API_KEY:
        raise ValueError("OPENWEATHER_API_KEY не установлен в .env")

    units = "metric" if unit == "C" else "imperial"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&units={units}&appid={OPENWEATHER_API_KEY}"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=5.0)
            response.raise_for_status()
            data = response.json()
            return {
                "temperature": data["main"]["temp"],
                "description": data["weather"][0]["description"]
            }
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                raise ValueError(f"Город '{city}' не найден")
            else:
                raise RuntimeError(f"Ошибка OpenWeather API: {e.response.status_code}")
        except httpx.TimeoutException:
            raise RuntimeError("Таймаут при запросе к OpenWeather API")
        except Exception as e:
            raise RuntimeError(f"Неизвестная ошибка: {str(e)}")
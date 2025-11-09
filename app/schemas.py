from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Схема для входящего запроса погоды
class WeatherRequest(BaseModel):
    city: str
    unit: str

# Схема для ответа с погодой
class WeatherResponse(BaseModel):
    city: str
    temperature: float
    description: str
    unit: str
    served_from_cache: bool

# Схема для записи в истории запросов
class WeatherQueryHistory(BaseModel):
    id: int
    city: str
    temperature: float
    description: str
    unit: str
    timestamp: datetime
    served_from_cache: bool
    client_ip: str

    class Config:
        from_attributes = True
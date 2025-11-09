from sqlalchemy import String, Boolean, DateTime, Float, func
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped


class Base(DeclarativeBase):
    pass


class WeatherQuery(Base):
    __tablename__ = 'weather_queries'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    city: Mapped[str] = mapped_column(String, index=True)
    temperature: Mapped[float] = mapped_column(Float)
    description: Mapped[str] = mapped_column(String)
    unit: Mapped[str] = mapped_column(String)
    timestamp: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    served_from_cache: Mapped[bool] = mapped_column(Boolean, default=False)
    client_ip: Mapped[str] = mapped_column(String)
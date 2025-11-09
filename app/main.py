# import logging
# from fastapi import FastAPI, Request
# from contextlib import asynccontextmanager
#
# from sqlalchemy import text
# from starlette.responses import JSONResponse
# from app.routers import weather  # noqa
# from app.database import get_session
#
#
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s %(levelname)s %(message)s'
# )
# logger = logging.getLogger(__name__)
#
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     from app.database import setup_database
#     await setup_database()  # создаёт таблицы при старте
#     yield
#
# app = FastAPI(title="Weather Query App", lifespan=lifespan)
# app.include_router(weather.router)
#
# @app.middleware("http")
# async def log_requests(request: Request, call_next):
#     client_ip = request.client.host if request.client else "unknown"
#     method = request.method
#     url = str(request.url)
#     logger.info(f"request start ip={client_ip} method={method} url={url}")
#     try:
#         response = await call_next(request)
#         logger.info(f"request end ip={client_ip} method={method} url={url} status={response.status_code}")
#         return response
#     except Exception as e:
#         logger.error(f"request error ip={client_ip} method={method} url={url} error={str(e)}")
#         return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
#
# @app.get("/")
# def read_root():
#     return {"message": "Welcome to the Weather Query App!"}
#
#
# @app.get("/health")
# async def health_check():
#     # Проверяем подключение к БД
#     from app.database import engine
#     try:
#         async with engine.connect() as conn:
#             await conn.execute(text("SELECT 1"))
#         return {"status": "ok", "db": "healthy"}
#     except Exception:
#         return {"status": "error", "db": "unhealthy"}
#

import logging
from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
from starlette.responses import JSONResponse
from app.routers import weather, history  # noqa
from sqlalchemy import text

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="Weather Query App", lifespan=lifespan)

app.include_router(weather.router)
app.include_router(history.router)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    method = request.method
    url = str(request.url)
    logger.info(f"request start ip={client_ip} method={method} url={url}")
    try:
        response = await call_next(request)
        logger.info(f"request end ip={client_ip} method={method} url={url} status={response.status_code}")
        return response
    except Exception as e:
        logger.error(f"request error ip={client_ip} method={method} url={url} error={str(e)}")
        return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

@app.get("/")
def read_root():
    return {"message": "Welcome to the Weather Query App!"}

@app.get("/health")
async def health_check():
    from app.database import engine
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ok", "db": "healthy"}
    except Exception:
        return {"status": "error", "db": "unhealthy"}
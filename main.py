from fastapi import FastAPI
from app.database.async_database import engine, Base
from loguru import logger
from app.routers.expense_category.router import expense_category_router

app = FastAPI()

# Include routers
app.include_router(expense_category_router)

# Async table creation
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


logger.add("app_logs.log", rotation="1 MB")

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    return response

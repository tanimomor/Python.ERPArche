from fastapi import FastAPI
from app.database.database import engine, Base
from loguru import logger

from app.routers import expense_category
from app.routers.expense_category import router
from app.routers.expense_category.router import expense_category_router
from app.routers.products import product

app = FastAPI()

# Create the database tables
Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(expense_category_router)
app.include_router(product.router)

logger.add("app_logs.log", rotation="1 MB")

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    return response

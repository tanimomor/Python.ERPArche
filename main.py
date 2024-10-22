from fastapi import FastAPI
from app.database.database import engine, Base
from app.routers import product
from loguru import logger
app = FastAPI()

# Create the database tables
Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(product.router)


logger.add("app_logs.log", rotation="1 MB")

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    return response

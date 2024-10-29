from fastapi import FastAPI
from app.database.database import engine, Base
from loguru import logger
from app.routers.products import product
from app.routers.leave_allowance import routers as leave_allowance_routers
from app.routers.create_expense.routers import router as create_expense_router
# import routers as leave_allowance_routers

app = FastAPI()

# Create the database tables
Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(product.router, prefix='/products', tags=['Products'])
app.include_router(leave_allowance_routers.router)
app.include_router(create_expense_router, prefix='/create_expense', tags=['Create Expense'])

logger.add("app_logs.log", rotation="1 MB")

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    return response

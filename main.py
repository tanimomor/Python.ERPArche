from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.database.database import engine, Base
from loguru import logger

from app.database.database import engine, Base
from app.routers.expense_category.router import expense_category_router
from app.routers.leave_allowances import routers as leave_allowance_routers
from app.routers.expenses.routers import router as create_expense_router
# import routers as leave_allowance_routers
from app.routers.leave_years import routers as leave_years_routers
from app.routers.financial_years import routers as financial_years_routers
from app.routers.my_leaves.router import my_leave_router
from app.routers.public_holidays import routers as public_holidays_routers
from app.routers.purchase_return.routers import purchase_return_router, purchase_return_router_utilities
from app.routers.sales_order.router import sales_order_router, sales_order_utilities
from app.routers.sales_qutation.router import sales_quotations_router
from app.routers.sales import router as sales_router
from app.routers.sales_return.routers import router as create_sales_return
# from app.routers.sales_return.routers import router as delete_sales_return
from app.routers.vouchers import router as voucher_router
from app.routers.products import router as product_router
from app.routers.customers import router as customer_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite's default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Create the database tables
Base.metadata.create_all(bind=engine)

app.include_router(my_leave_router, prefix="/my_leaves", tags=["My Leaves"])
app.include_router(purchase_return_router)
app.include_router(purchase_return_router_utilities)
app.include_router(sales_quotations_router)
app.include_router(sales_order_utilities)
app.include_router(sales_order_router)

app.include_router(sales_order_utilities)
app.include_router(sales_order_router)
# Include routers
app.include_router(expense_category_router)
# app.include_router(product.router, prefix='/products', tags=['Products'])
app.include_router(leave_allowance_routers.router)
app.include_router(leave_years_routers.router)
app.include_router(financial_years_routers.router)
app.include_router(public_holidays_routers.router)

app.include_router(sales_order_utilities)
app.include_router(sales_order_router)
app.include_router(sales_router.router)
app.include_router(create_expense_router, prefix='/expenses', tags=[' Expenses'])
# app.include_router(create_sales_return, prefix='/sales_return', tags=[' Sales Return'])
# app.include_router(create_expense_router, prefix='/create_expense', tags=['Create Expense'])
app.include_router(create_sales_return, prefix='/create_sales_return', tags=['Create Sales Return'])
app.include_router(voucher_router.router)
app.include_router(product_router.router)
app.include_router(customer_router.router)


logger.add("app_logs.log", rotation="1 MB")

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    return response

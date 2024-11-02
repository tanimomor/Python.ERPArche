from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

import os
from dotenv import load_dotenv

from alembic import context

from app.database.database import Base
# MODELS

from app.models.customers.customers import Customer
from app.models.employees.employees import Employee
from app.models.expense_categories.expense_categories import ExpenseCategory
from app.models.financial_years.financial_years import FinancialYear
from app.models.leave_types.leave_types import LeaveType
from app.models.leave_allowances.leave_allowances import LeaveAllowance
from app.models.leave_years.leave_years import LeaveYear
from app.models.my_leaves.my_leaves import MyLeave
from app.models.products.products import Product
from app.models.public_holidays.public_holidays import PublicHoliday
from app.models.sales.sales import Sale
from app.models.sales.sales_detail import SaleDetail
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from app.models.vouchers.vouchers import Voucher
from app.models.vouchers.vouchers import VoucherDetail
from app.models.warehouses.warehouses import Warehouse
from app.models.sales_quotation.sales_qutation import SalesQuotation, SalesQuotationDetail
# MODELS END

load_dotenv()

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config
config.set_main_option('sqlalchemy.url', os.getenv('DATABASE_URL'))

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

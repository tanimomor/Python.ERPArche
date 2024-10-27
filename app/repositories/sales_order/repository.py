from datetime import datetime

from sqlalchemy.orm import Session
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from app.schemas.sales_order.schema import SalesOrderCreate, SalesOrderUpdate


class SalesOrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_sales_order(self, order_data: SalesOrderCreate):
        # Initialize SalesOrder with status 'Pending' and related details
        sales_order = SalesOrder(
            sales_order_number=order_data.sales_order_number,
            reference_number=order_data.reference_number,
            date=datetime.now(),
            customer_id=order_data.customer_id,
            description=order_data.description,
            sales_order_status="PENDING"
        )
        self.db.add(sales_order)
        self.db.commit()
        self.db.refresh(sales_order)

        # Create related SalesOrderDetails
        for detail in order_data.details:
            subtotal = detail.quantity * detail.unit_price - detail.item_discount
            sales_order_detail = SalesOrderDetail(
                sales_order_id=sales_order.id,
                product_id=detail.product_id,
                quantity=detail.quantity,
                unit_price=detail.unit_price,
                subtotal=subtotal,
                item_discount=detail.item_discount
            )
            self.db.add(sales_order_detail)
        self.db.commit()
        self.db.refresh(sales_order)
        sales_order.details = self.db.query(SalesOrderDetail).filter_by(sales_order_id=sales_order.id).all()
        return sales_order

    def get_sales_order(self, order_id: int):
        # Fetch single SalesOrder with related details
        return (
            self.db.query(SalesOrder)
            .filter(SalesOrder.id == order_id)
            .first()
        )

    def get_all_sales_orders(self):
        # Fetch all SalesOrders
        return self.db.query(SalesOrder).all()

    def update_sales_order(self, order_id: int, order_data: SalesOrderUpdate):
        sales_order = self.get_sales_order(order_id)
        if not sales_order:
            return None
        if sales_order.sales_order_status not in ["Pending", "In Progress", "Canceled"]:
            return None  # Only update if the status is updatable

        sales_order.sales_order_status = order_data.sales_order_status
        if order_data.description:
            sales_order.description = order_data.description
        self.db.commit()
        self.db.refresh(sales_order)
        return sales_order

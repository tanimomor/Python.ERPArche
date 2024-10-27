from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.customers.customers import Customer
from app.models.products.products import Product
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from app.schemas.sales_order.schema import SalesOrderCreate, SalesOrderUpdate


class SalesOrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def _validate_order(self, order: SalesOrderCreate):
        if not order.details or len(order.details) == 0:
            raise HTTPException(status_code=400, detail="At least one product must be added to the sales order.")

        # Check if customer exists
        customer = self.db.query(Customer).filter_by(id=order.customer_id).first()
        if not customer:
            raise HTTPException(status_code=404, detail=f"Customer with ID {order.customer_id} not found.")

    def _create_sales_order_record(self, order: SalesOrderCreate) -> SalesOrder:
        sales_order = SalesOrder(
            sales_order_number=order.sales_order_number,
            reference_number=order.reference_number,
            date=datetime.now(),
            customer_id=order.customer_id,
            description=order.description,
            sales_order_status="PENDING"
        )
        self.db.add(sales_order)
        self.db.flush()  # This will assign an ID to sales_order
        return sales_order

    def _create_sales_order_details(self, order: SalesOrderCreate, sales_order_id: int):
        sales_order_details = []
        product_ids = set()

        for detail in order.details:
            if detail.product_id in product_ids:
                raise HTTPException(status_code=400,
                                    detail=f"Duplicate product ID {detail.product_id} detected in order details.")
            product = self._get_product(detail.product_id)
            subtotal = self._calculate_subtotal(detail)
            sales_order_detail = SalesOrderDetail(
                sales_order_id=sales_order_id,
                product_id=detail.product_id,
                quantity=detail.quantity,
                unit_price=detail.unit_price,
                subtotal=subtotal,
                item_discount=detail.item_discount
            )
            self.db.add(sales_order_detail)
            sales_order_details.append(sales_order_detail)
            product_ids.add(detail.product_id)

        return sales_order_details

    def _get_product(self, product_id: int) -> Product:
        product = self.db.query(Product).filter_by(id=product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found.")
        return product

    def _calculate_subtotal(self, detail) -> float:
        subtotal = (detail.quantity * detail.unit_price) - detail.item_discount
        if subtotal < 0:
            raise HTTPException(status_code=400,
                                detail=f"Discount exceeds total price for product ID {detail.product_id}. Subtotal cannot be negative.")
        return subtotal

    def create_sales_order(self, order: SalesOrderCreate):
        # Initialize SalesOrder with status 'Pending' and related details
        # Check if at least one product is provided in the order details
        self._validate_order(order)

        # Create the main SalesOrder record
        sales_order = self._create_sales_order_record(order)

        sales_order_details = self._create_sales_order_details(order, sales_order.id)

        self.db.commit()
        sales_order.details = sales_order_details
        return sales_order

    def update_sales_order(self, order_id: int, order: SalesOrderCreate):
        # Check if the sales order exists
        sales_order = self.db.query(SalesOrder).filter_by(id=order_id).first()
        if not sales_order:
            raise HTTPException(status_code=404, detail=f"Sales order with ID {order_id} not found.")

        # Update main SalesOrder record details
        sales_order.sales_order_number = order.sales_order_number
        sales_order.reference_number = order.reference_number
        sales_order.date = order.date or sales_order.date  # Preserve existing date if not provided
        sales_order.customer_id = order.customer_id
        sales_order.description = order.description
        sales_order.sales_order_status = order.sales_order_status or sales_order.sales_order_status  # Preserve status if not provided

        # Clear existing SalesOrderDetails
        existing_detail_ids = {detail.product_id for detail in sales_order.sales_order_details}
        sales_order.sales_order_details.clear()

        product_ids = set()

        # Create related SalesOrderDetails and calculate subtotal
        for detail in order.details:
            # Check if product exists
            product = self.db.query(Product).filter_by(id=detail.product_id).first()

            if detail.product_id in product_ids:
                raise HTTPException(status_code=400,
                                    detail=f"Duplicate product ID {detail.product_id} detected in order details.")

            if not product:
                raise HTTPException(status_code=404, detail=f"Product with ID {detail.product_id} not found.")

            subtotal = (detail.quantity * detail.unit_price) - detail.item_discount
            if subtotal < 0:
                raise HTTPException(status_code=400,
                                    detail=f"Discount exceeds total price for product ID {detail.product_id}. Subtotal cannot be negative.")

            sales_order_detail = SalesOrderDetail(
                sales_order_id=sales_order.id,  # Now you have the ID
                product_id=detail.product_id,
                quantity=detail.quantity,
                unit_price=detail.unit_price,
                subtotal=subtotal,
                item_discount=detail.item_discount
            )
            self.db.add(sales_order_detail)
            sales_order.details.append(sales_order_detail)

        # Commit all changes together
        self.db.commit()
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

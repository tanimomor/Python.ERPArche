from datetime import datetime
from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy import desc, asc
from sqlalchemy.orm import Session

from app.models.customers.customers import Customer
from app.models.products.products import Product
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail, SalesOrderStatus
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
            sales_order_status="COMPLETED"
        )
        self.db.add(sales_order)
        self.db.flush()  # This will assign an ID to sales_order
        return sales_order

    def _create_sales_order_details(self, order: SalesOrderCreate, sales_order_id: int):
        total_amount = 0.0
        new_details = {}  # Dictionary to store new SalesOrderDetail instances

        for detail in order.details:
            # Check if the product is already in new_details
            if detail.product_id in new_details:
                # Update the existing SalesOrderDetail in new_details
                existing_detail = new_details[detail.product_id]
                existing_detail.quantity += detail.quantity
                existing_detail.unit_price = detail.unit_price
                existing_detail.item_discount = detail.item_discount

                # Recalculate subtotal for the updated detail
                existing_detail.subtotal = self._calculate_subtotal(existing_detail)
                total_amount += existing_detail.subtotal
            else:
                # If no existing detail, create a new one
                subtotal = self._calculate_subtotal(detail)
                total_amount += subtotal

                sales_order_detail = SalesOrderDetail(
                    sales_order_id=sales_order_id,
                    product_id=detail.product_id,
                    quantity=detail.quantity,
                    unit_price=detail.unit_price,
                    subtotal=subtotal,
                    item_discount=detail.item_discount
                )
                new_details[detail.product_id] = sales_order_detail  # Store in the dictionary

        # Now add all new details to the session
        if new_details:
            self.db.add_all(new_details.values())  # Add all new details at once

        return total_amount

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

        total_amount = self._create_sales_order_details(order, sales_order.id)
        print("="*20, total_amount)
        sales_order.total_amount = total_amount

        self.db.commit()
        self.db.refresh(sales_order)

        sales_order.details = self.db.query(SalesOrderDetail).filter_by(sales_order_id=sales_order.id).all()
        return sales_order

    def list_sales_orders(
            self,
            page: int = 1,
            limit: int = 10,
            search: Optional[str] = None,
            order_status: Optional[str] = None,
            date_from: Optional[datetime] = None,
            date_to: Optional[datetime] = None,
            customer_id: Optional[int] = None,
            sort_by: Optional[str] = "date",
            order: Optional[str] = "asc"
    ) -> List[SalesOrder]:
        # Start with the base query
        query = self.db.query(SalesOrder)

        # Conditionally join with Customer if searching by name or sorting by customer
        if search or sort_by == "customer":
            query = query.join(Customer)

        # Apply search filter if provided
        if search:
            query = query.filter(
                (Customer.name.ilike(f"%{search}%")) |
                (SalesOrder.sales_order_number.ilike(f"%{search}%"))
            )

        # Apply additional filters
        if customer_id:
            query = query.filter(SalesOrder.customer_id == customer_id)
        if order_status:
            query = query.filter(SalesOrder.sales_order_status == order_status)
        if date_from and date_to:
            query = query.filter(SalesOrder.date.between(date_from, date_to))
        elif date_from:
            query = query.filter(SalesOrder.date >= date_from)
        elif date_to:
            query = query.filter(SalesOrder.date <= date_to)

        # Sorting based on provided sort_by and order parameters
        sort_column = {
            "date": SalesOrder.date,
            "status": SalesOrder.sales_order_status,
            "customer": Customer.id,
            "total_amount": SalesOrder.total_amount
        }.get(sort_by, SalesOrder.date)  # Default to "date" if sort_by is invalid

        sort_order = desc(sort_column) if order == "desc" else asc(sort_column)
        query = query.order_by(sort_order)

        # Pagination
        total_orders = query.count()
        sales_orders = query.offset((page - 1) * limit).limit(limit).all()

        return sales_orders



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

    # def update_sales_order(self, order_id: int, order_data: SalesOrderUpdate):
    #     sales_order = self.get_sales_order(order_id)
    #     if not sales_order:
    #         return None
    #     if sales_order.sales_order_status not in ["Pending", "In Progress", "Canceled"]:
    #         return None  # Only update if the status is updatable

    #     sales_order.sales_order_status = order_data.sales_order_status
    #     if order_data.description:
    #         sales_order.description = order_data.description
    #     self.db.commit()
    #     self.db.refresh(sales_order)
    #     return sales_order

    #delete sales order
    def delete_sales_order_by_id(self, order_id: int):
        sales_order = self.db.query(SalesOrder).filter(SalesOrder.id == order_id).first()
        if not sales_order:
            raise HTTPException(status_code=404, detail="Sales order not found")
        if sales_order.sales_order_status == SalesOrderStatus.COMPLETED:
            raise HTTPException(status_code=403, detail="Completed orders cannot be deleted")
        self.db.delete(sales_order)
        self.db.commit()
        return {"message": "Sales order deleted successfully"}
    
    def update_sales_order(self, order_id: int, order_data: SalesOrderUpdate):
        sales_order = self.db.query(SalesOrder).filter(SalesOrder.id == order_id).first()

        if not sales_order:
            return None

        # Update fields of the SalesOrder
        sales_order.sales_order_number = order_data.sales_order_number
        sales_order.reference_number = order_data.reference_number
        sales_order.date = order_data.date
        sales_order.customer_id = order_data.customer_id
        sales_order.description = order_data.description
        sales_order.sales_order_status = order_data.sales_order_status
        
        # Manage SalesOrderDetails
        existing_details = {detail.product_id: detail for detail in sales_order.sales_order_details}
        new_details = {detail.product_id: detail for detail in order_data.sales_order_details}

        # Update existing and add new details
        # Remove missing details
        for product_id in existing_details.keys():
            if product_id not in new_details:
                self.db.delete(existing_details[product_id])

        total_amount = 0.0
        
        for product_id, detail in new_details.items():
            if product_id in existing_details:
                existing_detail = existing_details[product_id]
                existing_detail.quantity = detail.quantity
                existing_detail.unit_price = detail.unit_price
                existing_detail.subtotal = self._calculate_subtotal(detail)
                existing_detail.item_discount = detail.item_discount
                total_amount += self._calculate_subtotal(detail)
            else:
                new_detail = SalesOrderDetail(**detail.model_dump(), sales_order_id=sales_order.id)  # Use model_dump()
                total_amount += self._calculate_subtotal(detail)
                self.db.add(new_detail)

        sales_order.total_amount = total_amount
        self.db.commit()
        self.db.refresh(sales_order)
        return sales_order
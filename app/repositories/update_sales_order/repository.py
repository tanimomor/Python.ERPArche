from sqlalchemy.orm import Session
from fastapi.exceptions import HTTPException
from ...models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from ...schemas.update_sales_order.schema import SalesOrderUpdate


class SalesOrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def __calculate_subtotal(self, detail) -> float:
        subtotal = (detail.quantity * detail.unit_price) - detail.item_discount
        if subtotal < 0:
            raise HTTPException(status_code=400,
                                detail=f"Discount exceeds total price for product ID {detail.product_id}. Subtotal cannot be negative.")
        return subtotal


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
                
        for product_id, detail in new_details.items():
            if product_id in existing_details:
                existing_detail = existing_details[product_id]
                existing_detail.quantity = detail.quantity
                existing_detail.unit_price = detail.unit_price
                existing_detail.subtotal = self.__calculate_subtotal(detail)
                existing_detail.item_discount = detail.item_discount
            else:
                new_detail = SalesOrderDetail(**detail.model_dump(), sales_order_id=sales_order.id)  # Use model_dump()
                self.db.add(new_detail)


        self.db.commit()
        self.db.refresh(sales_order)
        return sales_order


    def get_sales_order(self, order_id: int):
        sales_order = self.db.query(SalesOrder).filter(SalesOrder.id == order_id).first()
        return sales_order
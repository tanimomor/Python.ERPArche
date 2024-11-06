# app/repository/sales_return/repository.py
from decimal import Decimal
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.sales_return.sales_return import SalesReturn, SalesReturnDetail, Status
from app.schemas.sales_return.schemas import SalesReturnCreateSchema, SalesReturnUpdateSchema


class SalesReturnRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_sales_return(self, sales_return_data: SalesReturnCreateSchema):
        sales_return = SalesReturn(
            return_number=sales_return_data.return_number,
            reference_number=sales_return_data.reference_number,
            return_date=sales_return_data.return_date,
            reason=sales_return_data.reason,
            customer_id=sales_return_data.customer_id,
            processed_by=sales_return_data.processed_by,
            original_sale_id=sales_return_data.original_sale_id,
            status="PENDING"
        )
        for detail in sales_return_data.sales_return_details:
            sales_return.sales_return_details.append(
                SalesReturnDetail(
                    product_id=detail.product_id,
                    quantity_returned=detail.quantity_returned,
                    unit_price=detail.unit_price,
                    sub_total=detail.sub_total,
                    item_discount=detail.item_discount,
                )
            )
        self.db.add(sales_return)
        self.db.commit()
        self.db.refresh(sales_return)
        return sales_return

    def get_sales_return(self, sales_return_id: int):
        return self.db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()

    def get_all_sales_returns(self):
        return self.db.query(SalesReturn).all()

    def delete_sales_return(self, sales_return_id: int):
        sales_return = self.db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()

        if not sales_return:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales return not found.")

        if sales_return.status != Status.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only sales returns with 'Pending' status can be deleted."
            )

        self.db.delete(sales_return)
        self.db.commit()
        return {"message": "Sales return deleted successfully"}

    def update_sales_return(self, sales_return_id: int, update_data: SalesReturnUpdateSchema):
        sales_return = self.db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()

        if not sales_return:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales return not found.")

        if sales_return.status != Status.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pending sales returns can be updated."
            )

        for detail_update in update_data.sales_return_details:
            sale_detail = self.db.query(SalesReturnDetail).filter(
                SalesReturnDetail.sales_return_id == sales_return_id,
                SalesReturnDetail.product_id == detail_update.product_id
            ).first()

            if not sale_detail:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid product in sales return.")
            if detail_update.quantity_returned > sale_detail.quantity_returned:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Quantity returned for product {detail_update.product_id} exceeds original sale quantity."
                )

            sale_detail.quantity_returned = detail_update.quantity_returned
            sale_detail.item_discount = detail_update.item_discount if detail_update.item_discount is not None else sale_detail.item_discount
            sale_detail.sub_total = Decimal(detail_update.quantity_returned) * sale_detail.unit_price

        total_return_amount = sum(detail.sub_total for detail in sales_return.sales_return_details)

        self.db.commit()
        self.db.refresh(sales_return)
        return sales_return

# app/repository/create_sales_return/repository.py
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.create_sales_return.models import SalesReturn, SalesReturnDetail, Status
from app.schemas.create_sales_return.schemas import SalesReturnCreateSchema
from app.schemas.update_sales_return.schemas import SalesReturnUpdateSchema


def create_sales_return(db: Session, sales_return_data: SalesReturnCreateSchema):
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
    db.add(sales_return)
    db.commit()
    db.refresh(sales_return)
    return sales_return

def get_sales_return(db: Session, sales_return_id: int):
    return db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()


def update_sales_return(db: Session, sales_return_id: int, update_data: SalesReturnUpdateSchema):
    # Fetch the sales return and check if it's in 'Pending' status
    sales_return = db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()
    if not sales_return:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales return not found.")
    # print('Hello', sales_return.status.value)
    # print('Hello',Status.PENDING)
    if sales_return.status != Status.PENDING:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Only pending sales returns can be updated.")

    # Validate each updated detail item against the original sale details
    for detail_update in update_data.sales_return_details:
        sale_detail = db.query(SalesReturnDetail).filter(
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

        # Update the details
        sale_detail.quantity_returned = detail_update.quantity_returned
        sale_detail.item_discount = detail_update.item_discount if detail_update.item_discount is not None else sale_detail.item_discount
        sale_detail.sub_total = Decimal(detail_update.quantity_returned) * sale_detail.unit_price  # Convert to Decimal

    # Recalculate the total return amount after updates
    total_return_amount = sum(detail.sub_total for detail in sales_return.sales_return_details)

    # Commit the transaction to save changes
    db.commit()
    db.refresh(sales_return)

    # Return the updated sales return object
    return sales_return
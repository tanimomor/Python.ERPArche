# app/repository/sales_return/repository.py
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.sales_return.models import SalesReturn, SalesReturnDetail, Status
from app.schemas.sales_return.schemas import SalesReturnCreateSchema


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

# def get_sales_return(db: Session, sales_return_id: int):
#     return db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()
def get_sales_return(db: Session, sales_return_id: int):
    sales_return = db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()
    if sales_return is None:
        return {"message": "Data not available"}
    return sales_return



def delete_sales_return(db: Session, sales_return_id: int):
    sales_return = db.query(SalesReturn).filter(SalesReturn.id == sales_return_id).first()

    if not sales_return:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales return not found.")

    if sales_return.status != Status.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only sales returns with 'Pending' status can be deleted."
        )

    db.delete(sales_return)
    db.commit()
    return {"message": "Sales return deleted successfully"}
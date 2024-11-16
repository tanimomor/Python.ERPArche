from fastapi import HTTPException
from sqlalchemy.orm import Session
from ...models.sales.sales import Sale
from ...models.sales.sales_detail import SaleDetail
from ...schemas.sales.schema import CreateSale, EmployeeID

class SaleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_sale(self, sale_data: CreateSale, sale_by: EmployeeID):
        try:
            # Start transaction
            #with self.db.begin():
            sale = Sale(
                sale_number=sale_data.sale_number,
                reference_number=sale_data.reference_number,
                description=sale_data.description,
                customer_id=sale_data.customer_id,
                sale_by=sale_by.sale_by
            )
            
            self.db.add(sale)
            self.db.flush()
            
            sale_details = []
            for detail_data in sale_data.details:
                sale_detail = SaleDetail(
                    quantity=detail_data.quantity,
                    unit_price=detail_data.unit_price,
                    sub_total=(detail_data.unit_price * detail_data.quantity) - detail_data.item_discount,
                    item_discount=detail_data.item_discount,
                    product_id=detail_data.product_id,
                    sale_id=sale.id
                )
                sale_details.append(sale_detail)

            self.db.add_all(sale_details)  # Bulk insert SaleDetails
            self.db.commit()
            self.db.refresh(sale)
            return sale
        
        except Exception as e:
            self.db.rollback()  # Roll back if there's an error
            raise HTTPException(status_code=400, detail="Error creating sale and details")


    def get_all_sales(self):
        sales_order = self.db.query(Sale).all()
        return sales_order
    
    def get_sales(self, sale_id: int):
        sales_order = self.db.query(Sale).filter(Sale.id == sale_id).first()
        return sales_order
    
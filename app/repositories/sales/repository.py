from sqlalchemy.orm import Session
from ...models.sales.sales import Sale
from ...models.sales.sales_detail import SaleDetail
from ...schemas.sales.schema import CreateSale, EmployeeID

class SaleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_sale(self, sale_data: CreateSale, sale_by:EmployeeID):
        # Create the Sale instance
        sale = Sale(
            sale_number=sale_data.sale_number,
            reference_number=sale_data.reference_number,
            description=sale_data.description,
            customer_id=sale_data.customer_id,
            sale_by=sale_by.sale_by
        )
        
        # Persist Sale to get the sale_number before adding SaleDetails
        self.db.add(sale)
        self.db.commit()
        self.db.refresh(sale)  # Refresh to get the generated sale number and other fields

        # Add SaleDetails with the created sale_number
        for detail_data in sale_data.details:
            sale_detail = SaleDetail(
                quantity = detail_data.quantity,
                unit_price = detail_data.unit_price,
                sub_total = (detail_data.unit_price * detail_data.quantity) - detail_data.item_discount ,  # Calculate subtotal
                item_discount = detail_data.item_discount,
                product_id = detail_data.product_id,
                sale_id = sale.id  # Use the created sale_number
            )
            sale.sale_details.append(sale_detail)
        
        # Persist SaleDetails to the database
        self.db.commit()  # Commit after adding SaleDetails
        self.db.refresh(sale)
        return sale  # Return the created Sale instance
    
    def get_all_sales(self):
        sales_order = self.db.query(Sale).all()
        return sales_order
    
    def get_sales(self, sale_id: int):
        sales_order = self.db.query(Sale).filter(Sale.id == sale_id).first()
        return sales_order
    
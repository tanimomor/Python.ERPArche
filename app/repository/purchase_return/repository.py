from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models.employees.employees import Employee
from app.models.purchase.purchase import Purchase
from app.models.purchase_return.purchase_return import PurchaseReturn, PurchaseReturnDetail
from app.models.suppliers.suppliers import Supplier
from app.schemas.purchase_return.schemas import PurchaseReturnCreate


class PurchaseReturnRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_existing_purchase_return(self, original_purchase_id: int):
        return self.db.query(PurchaseReturn).filter(
            PurchaseReturn.original_purchase_id == original_purchase_id
        ).first()

    def get_original_purchase(self, purchase_id: int):
        return self.db.query(Purchase).filter(Purchase.id == purchase_id).first()

    def get_supplier(self, supplier_id: int):
        return self.db.query(Supplier).filter(Supplier.id == supplier_id).first()

    def get_employee(self, employee_id: int):
        return self.db.query(Employee).filter(Employee.id == employee_id).first()

    def create_purchase_return(self, purchase_return_data: PurchaseReturnCreate, original_purchase):
        new_purchase_return = PurchaseReturn(
            return_number=purchase_return_data.return_number,
            reference_number=purchase_return_data.reference_number,
            return_date=datetime.now(),
            reason=purchase_return_data.reason,
            supplier_id=original_purchase.supplier_id,
            processed_by=purchase_return_data.processed_by,
            original_purchase_id=purchase_return_data.original_purchase_id,
            status="Pending",
            total_amount=Decimal(0)
        )
        self.db.add(new_purchase_return)
        self.db.flush()  # Flush to assign an ID
        return new_purchase_return

    def add_purchase_return_detail(self, purchase_return_id: int, detail_data, sub_total: Decimal, item_discount: Decimal, unit_price: Decimal):
        new_detail = PurchaseReturnDetail(
            purchase_return_id=purchase_return_id,
            product_id=detail_data.product_id,
            quantity_returned=detail_data.quantity_returned,
            unit_price=unit_price,
            sub_total=sub_total,
            item_discount=item_discount
        )
        self.db.add(new_detail)

    def update_purchase_return_total(self, purchase_return, total_amount: Decimal):
        purchase_return.total_amount = total_amount
        self.db.commit()
        self.db.refresh(purchase_return)

    def get_purchase_return_by_id(self, purchase_return_id: int) -> Optional[PurchaseReturn]:
        return self.db.query(PurchaseReturn).filter(PurchaseReturn.id == purchase_return_id).first()

    def delete_purchase_return_details(self, purchase_return_id: int):
        self.db.query(PurchaseReturnDetail).filter(
            PurchaseReturnDetail.purchase_return_id == purchase_return_id
        ).delete()
        self.db.flush()  # Flush to ensure the delete operation is applied

    def delete_purchase_return(self, purchase_return: PurchaseReturn):
        self.db.delete(purchase_return)
        self.db.commit()  # Commit the transaction to finalize the deletion

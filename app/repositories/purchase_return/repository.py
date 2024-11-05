from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from fastapi import HTTPException
from sqlalchemy.orm import Session
from starlette import status

from app.models.employees.employees import Employee
from app.models.purchase.purchase import Purchase, PurchaseDetail
from app.models.purchase_return.purchase_return import PurchaseReturn, PurchaseReturnDetail
from app.models.suppliers.suppliers import Supplier
from app.schemas.purchase_return.schemas import PurchaseReturnCreate, PurchaseReturnDetailCreate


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

    def update_purchase_return(self, purchase_return_id: int, purchase_return_data: PurchaseReturnCreate):
        # Fetch the existing purchase return
        purchase_return = self.get_purchase_return_by_id(purchase_return_id)
        if not purchase_return:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase return not found"
            )

        # Update fields with incoming data
        purchase_return.return_number = purchase_return_data.return_number
        purchase_return.reference_number = purchase_return_data.reference_number
        purchase_return.reason = purchase_return_data.reason
        purchase_return.processed_by = purchase_return_data.processed_by
        purchase_return.original_purchase_id = purchase_return_data.original_purchase_id
        purchase_return.return_date = datetime.now()

        # Update status if provided
        if purchase_return_data.status:
            purchase_return.status = purchase_return_data.status

        self.db.commit()
        self.db.refresh(purchase_return)

        return purchase_return

    def update_purchase_return_details(self, purchase_return_id: int, details: List[PurchaseReturnDetailCreate]):
        # Step 1: Load existing details into a dictionary by product_id
        existing_details = {
            detail.product_id: detail for detail in self.db.query(PurchaseReturnDetail)
            .filter(PurchaseReturnDetail.purchase_return_id == purchase_return_id)
            .all()
        }

        # Step 2: Fetch the original purchase details
        original_purchase_id = self.db.query(PurchaseReturn).filter(
            PurchaseReturn.id == purchase_return_id
        ).first().original_purchase_id

        original_purchase_details = {
            detail.product_id: detail for detail in self.db.query(PurchaseDetail)
            .filter(PurchaseDetail.purchase_id == original_purchase_id)
            .all()
        }

        # Track product IDs to check for duplicates
        updated_product_ids = set()
        new_product_ids = set()

        # Step 3: Add or update details
        for detail_data in details:
            # Check for duplicate products in the new details list
            if detail_data.product_id in new_product_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Duplicate product ID {detail_data.product_id} in purchase return details."
                )
            new_product_ids.add(detail_data.product_id)

            # Retrieve the unit price from the original purchase details
            original_detail = original_purchase_details.get(detail_data.product_id)
            if not original_detail:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product ID {detail_data.product_id} is not part of the original purchase"
                )

            unit_price = original_detail.unit_price

            if detail_data.product_id in existing_details:
                # Update existing detail
                existing_detail = existing_details[detail_data.product_id]
                existing_detail.quantity_returned = detail_data.quantity_returned
                existing_detail.unit_price = unit_price  # Use original unit price
                existing_detail.sub_total = Decimal(detail_data.quantity_returned) * unit_price
                updated_product_ids.add(detail_data.product_id)
            else:
                # Add new detail
                sub_total = Decimal(detail_data.quantity_returned) * unit_price
                self.add_purchase_return_detail(purchase_return_id, detail_data, sub_total, Decimal(0), unit_price)

        # Step 4: Remove details that are no longer in the new details list
        for product_id, detail in existing_details.items():
            if product_id not in updated_product_ids:
                self.db.delete(detail)

        # Flush changes to the database
        self.db.flush()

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

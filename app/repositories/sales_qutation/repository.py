from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.customers.customers import Customer
from app.models.products.products import Product
from app.models.sales_quotation.sales_qutation import SalesQuotation, SalesQuotationDetail, SalesQuotationStatus
from app.schemas.sales_qutation.schema import SalesQuotationResponse, SalesQuotationCreate, SalesQuotationDetailResponse


class SalesQuotationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_sales_quotations(
        self,
        page: int = 1,
        page_size: int = 10,
        customer_id: Optional[int] = None,
        status: Optional[SalesQuotationStatus] = None,
        sort_by: str = "date",
        order: str = "desc"
    ):
        query = self.db.query(SalesQuotation)

        # Apply filtering
        if customer_id:
            query = query.filter(SalesQuotation.customer_id == customer_id)
        if status:
            query = query.filter(SalesQuotation.sales_quotation_status == status)

        # Apply sorting
        sort_column = getattr(SalesQuotation, sort_by, SalesQuotation.date)
        if order.lower() == "desc":
            sort_column = sort_column.desc()
        query = query.order_by(sort_column)

        # Apply pagination
        offset = (page - 1) * page_size
        sales_quotations = query.offset(offset).limit(page_size).all()

        # Convert enum values to strings for the response
        for quotation in sales_quotations:
            quotation.sales_quotation_status = quotation.sales_quotation_status.value

        return sales_quotations

    def get_sales_quotation(self, quotation_id: int):
        quotation = self.db.query(SalesQuotation).filter(SalesQuotation.id == quotation_id).first()
        if not quotation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales quotation not found")

        # Convert enum value to string
        quotation.sales_quotation_status = quotation.sales_quotation_status.value
        return quotation

    def create_sales_quotation(self, quotation: SalesQuotationCreate):
        # Check for existing sales quotation number
        if self.get_quotation_by_number(quotation.sales_quotation_number):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Sales quotation number already exists"
            )

        # Check if customer exists
        self.validate_customer(quotation.customer_id)

        # Create the sales quotation
        db_quotation = SalesQuotation(
            sales_quotation_number=quotation.sales_quotation_number,
            reference_number=quotation.reference_number,
            date=datetime.now(),
            customer_id=quotation.customer_id,
            description=quotation.description,
            sales_quotation_status=SalesQuotationStatus.pending,
        )
        self.db.add(db_quotation)
        self.db.flush()  # Pre-save to get the quotation ID

        # Process each detail item
        self.add_details(db_quotation.id, quotation.sales_quotation_details)

        self.db.commit()
        self.db.refresh(db_quotation)
        db_quotation.sales_quotation_status = db_quotation.sales_quotation_status.value
        return db_quotation

    def get_quotation_by_number(self, sales_quotation_number: str):
        return self.db.query(SalesQuotation).filter(
            SalesQuotation.sales_quotation_number == sales_quotation_number).first()

    def validate_customer(self, customer_id: int):
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )

    def add_details(self, sales_quotation_id: int, details: list):
        invalid_product_ids = []
        seen_product_ids = set()
        for detail in details:
            if detail.product_id in seen_product_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Duplicate product ID {detail.product_id} found in the request."
                )
            seen_product_ids.add(detail.product_id)

            product = self.db.query(Product).filter(Product.id == detail.product_id).first()
            if not product:
                invalid_product_ids.append(detail.product_id)
                continue
            if detail.item_discount > detail.unit_price:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Item discount cannot be greater than unit price for product ID {detail.product_id}"
                )

            sub_total = (detail.quantity * detail.unit_price) - detail.item_discount

            db_detail = SalesQuotationDetail(
                sales_quotation_id=sales_quotation_id,
                product_id=detail.product_id,
                quantity=detail.quantity,
                unit_price=detail.unit_price,
                sub_total=sub_total,
                item_discount=detail.item_discount
            )
            self.db.add(db_detail)

        if invalid_product_ids:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": "One or more product IDs not found", "invalid_ids": invalid_product_ids}
            )

    def update_sales_quotation(self, quotation_id: int, quotation: SalesQuotationCreate) -> SalesQuotationResponse:
        # Fetch the existing sales quotation
        db_quotation = self.db.query(SalesQuotation).filter(SalesQuotation.id == quotation_id).first()
        if not db_quotation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales quotation not found")

        # Check if the sales quotation number is unique
        existing_quotation_number = self.db.query(SalesQuotation).filter(
            SalesQuotation.sales_quotation_number == quotation.sales_quotation_number,
            SalesQuotation.id != quotation_id
        ).first()
        if existing_quotation_number:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sales quotation number already exists")

        # Validate customer if changed
        if db_quotation.customer_id != quotation.customer_id:
            self.validate_customer(quotation.customer_id)

        # Update the main quotation fields
        db_quotation.sales_quotation_number = quotation.sales_quotation_number
        db_quotation.reference_number = quotation.reference_number
        db_quotation.customer_id = quotation.customer_id
        db_quotation.description = quotation.description
        db_quotation.date = datetime.now()

        # Update or add details
        self.update_details(quotation_id, quotation.sales_quotation_details)

        # Commit and refresh
        self.db.commit()
        self.db.refresh(db_quotation)

        # Fetch updated details for response
        updated_details = self.db.query(SalesQuotationDetail).filter(
            SalesQuotationDetail.sales_quotation_id == quotation_id
        ).all()

        return SalesQuotationResponse(
            id=db_quotation.id,
            sales_quotation_number=db_quotation.sales_quotation_number,
            reference_number=db_quotation.reference_number,
            customer_id=db_quotation.customer_id,
            description=db_quotation.description,
            date=db_quotation.date,
            sales_quotation_status=db_quotation.sales_quotation_status.value,
            sales_quotation_details=[
                SalesQuotationDetailResponse(
                    id=db_detail.id,
                    product_id=db_detail.product_id,
                    quantity=db_detail.quantity,
                    unit_price=db_detail.unit_price,
                    sub_total=db_detail.sub_total,
                    item_discount=db_detail.item_discount
                ) for db_detail in updated_details
            ]
        )

    def update_details(self, quotation_id: int, details: list):
        # Fetch existing details and prepare sets for tracking
        existing_details = self.db.query(SalesQuotationDetail).filter(
            SalesQuotationDetail.sales_quotation_id == quotation_id).all()
        existing_detail_ids = {detail.id for detail in existing_details}
        new_detail_ids = set()
        seen_product_ids = set()
        invalid_product_ids = []
        # Process each detail item
        for detail in details:
            sub_total = (detail.quantity * detail.unit_price) - detail.item_discount
            product = self.db.query(Product).filter(Product.id == detail.product_id).first()
            if not product:
                invalid_product_ids.append(detail.product_id)
                continue
            if detail.product_id in seen_product_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Duplicate product ID {detail.product_id} found in the request."
                )
            seen_product_ids.add(detail.product_id)

            if hasattr(detail, 'id') and detail.id in existing_detail_ids:
                # Update existing detail
                db_detail = self.db.query(SalesQuotationDetail).filter(SalesQuotationDetail.id == detail.id).first()
                db_detail.quantity = detail.quantity
                db_detail.unit_price = detail.unit_price
                db_detail.sub_total = sub_total
                db_detail.item_discount = detail.item_discount
            else:
                # Add new detail
                db_detail = SalesQuotationDetail(
                    sales_quotation_id=quotation_id,
                    product_id=detail.product_id,
                    quantity=detail.quantity,
                    unit_price=detail.unit_price,
                    sub_total=sub_total,
                    item_discount=detail.item_discount
                )
                self.db.add(db_detail)
            new_detail_ids.add(db_detail.id)

        if invalid_product_ids:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": "One or more product IDs not found", "invalid_ids": invalid_product_ids}
            )

        # Delete details no longer in the input
        for detail in existing_details:
            if detail.id not in new_detail_ids:
                self.db.delete(detail)

    def delete_sales_quotation(self, quotation_id: int) -> SalesQuotationResponse:
        # Fetch the sales quotation
        db_quotation = self.db.query(SalesQuotation).filter(SalesQuotation.id == quotation_id).first()
        if not db_quotation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales quotation not found")

        # Fetch associated details
        quotation_details = self.db.query(SalesQuotationDetail).filter(
            SalesQuotationDetail.sales_quotation_id == quotation_id).all()

        # Prepare response data before deletion
        response_data = SalesQuotationResponse(
            id=db_quotation.id,
            sales_quotation_number=db_quotation.sales_quotation_number,
            reference_number=db_quotation.reference_number,
            customer_id=db_quotation.customer_id,
            description=db_quotation.description,
            date=db_quotation.date,
            sales_quotation_status=db_quotation.sales_quotation_status.value,
            sales_quotation_details=[
                SalesQuotationDetailResponse(
                    id=detail.id,
                    product_id=detail.product_id,
                    quantity=detail.quantity,
                    unit_price=detail.unit_price,
                    sub_total=detail.sub_total,
                    item_discount=detail.item_discount
                ) for detail in quotation_details
            ]
        )

        # Delete associated details and the quotation itself
        self.db.query(SalesQuotationDetail).filter(SalesQuotationDetail.sales_quotation_id == quotation_id).delete(
            synchronize_session=False)
        self.db.delete(db_quotation)
        self.db.commit()

        return response_data
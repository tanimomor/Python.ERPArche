from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...database.database import get_db  # Function to get the DB session
from ...schemas.voucher.schema import VoucherCreate, VoucherResponse  # Pydantic schemas for voucher
from ...repositories.vouchers.repository import VoucherRepository  # VoucherRepository class

router = APIRouter(tags=["Voucher Segment"])

@router.post("/vouchers/", response_model=VoucherResponse)
async def create_voucher(voucher_data: VoucherCreate, db: Session = Depends(get_db)):
    repo = VoucherRepository(db)

    try:
        voucher = repo.create_voucher(voucher_data)
        # Constructing the response using the created voucher instance
        return VoucherResponse(
            id=voucher.id,
            voucher_type=voucher.voucher_type,
            voucher_number=voucher.voucher_number,
            reference_number=voucher.reference_number,
            description=voucher.description,
            account_name=voucher.account_name,
            details=[
                {
                    "id": detail.id,
                    "account_name": detail.account_name,
                    "debit_amount": detail.debit_amount,
                    "credit_amount": detail.credit_amount,
                    "note": detail.note
                }
                for detail in voucher.voucher_details
            ]
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/vouchers/{voucher_id}", response_model=VoucherResponse)
async def get_voucher(voucher_id: int, db: Session = Depends(get_db)):
    repo = VoucherRepository(db)
    voucher = repo.get_voucher(voucher_id)
    if voucher is None:
        raise HTTPException(status_code=404, detail="Voucher not found")

    return VoucherResponse(
        id=voucher.id,
        voucher_type=voucher.voucher_type,
        voucher_number=voucher.voucher_number,
        reference_number=voucher.reference_number,
        description=voucher.description,
        account_name=voucher.account_name,
        details=[
            {
                "id": detail.id,
                "account_name": detail.account_name,
                "debit_amount": detail.debit_amount,
                "credit_amount": detail.credit_amount,
                "note": detail.note
            }
            for detail in voucher.voucher_details
        ]
    )

@router.get("/vouchers/", response_model=list[VoucherResponse])
async def get_all_vouchers(db: Session = Depends(get_db)):
    repo = VoucherRepository(db)
    vouchers = repo.get_all_vouchers()
    if not vouchers:
        raise HTTPException(status_code=404, detail="No vouchers found")
    
    return [
        VoucherResponse(
            id=voucher.id,
            voucher_type=voucher.voucher_type,
            voucher_number=voucher.voucher_number,
            reference_number=voucher.reference_number,
            description=voucher.description,
            account_name=voucher.account_name,
            details=[
                {
                    "id": detail.id,
                    "account_name": detail.account_name,
                    "debit_amount": detail.debit_amount,
                    "credit_amount": detail.credit_amount,
                    "note": detail.note
                }
                for detail in voucher.voucher_details
            ]
        )
        for voucher in vouchers
    ]

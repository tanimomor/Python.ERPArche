from sqlalchemy.orm import Session
from ...models.vouchers.vouchers import Voucher, VoucherDetail  # Adjust the import path as needed
from ...schemas.voucher.schema import VoucherCreate, VoucherDetailCreate  # Adjust the import path as needed

class VoucherRepository:
    def __init__(self, db: Session):
        self.db = db


    def create_voucher(self, voucher_data: VoucherCreate):
        # Create the Voucher instance
        voucher = Voucher(
            voucher_type = voucher_data.voucher_type,
            voucher_number = voucher_data.voucher_number,
            reference_number = voucher_data.reference_number,
            description = voucher_data.description,
            account_name = voucher_data.account_name
        )

        # Persist Voucher to get the voucher ID before adding VoucherDetails
        self.db.add(voucher)
        self.db.commit()
        self.db.refresh(voucher)  # Refresh to get the generated voucher ID and other fields

        # Add VoucherDetails with the created voucher_id
        for detail_data in voucher_data.voucher_details:
            voucher_detail = VoucherDetail(
                account_name = detail_data.account_name,
                debit_amount = detail_data.debit_amount,
                credit_amount = detail_data.credit_amount,
                note = detail_data.note,
                voucher_id = voucher.id  # Use the created voucher's ID
            )
            voucher.voucher_details.append(voucher_detail)

        # Persist VoucherDetails to the database
        self.db.commit()  # Commit after adding VoucherDetails
        self.db.refresh(voucher)
        return voucher  # Return the created Voucher instance

    def get_all_vouchers(self):
        vouchers = self.db.query(Voucher).all()
        return vouchers

    def get_voucher(self, voucher_id: int):
        voucher = self.db.query(Voucher).filter(Voucher.id == voucher_id).first()
        return voucher

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...database.database import get_db  # Your function to get the DB session
from ...schemas.sales.schema import CreateSale, SaleResponse,EmployeeID  # Import your Pydantic schemas
from ...repositories.sales.repository import SaleRepository  # Your SaleRepository class

router = APIRouter(tags=["Sales Segment"])

@router.post("/sales/", response_model=SaleResponse)
async def create_sale(sale: CreateSale, employee_id: EmployeeID, db: Session = Depends(get_db)):
    repo = SaleRepository(db)
    try:
        sale = repo.create_sale(sale, employee_id)
        # Constructing the response using the created sale instance
        return SaleResponse(
        id=sale.id,
        sale_number=sale.sale_number,
        reference_number=sale.reference_number,
        description=sale.description,
        date=str(sale.date),
        customer_id=sale.customer_id,
        sale_by=sale.sale_by,
        details=[
            {
                "id": detail.id,
                "product_id": detail.product_id,
                "quantity": detail.quantity,
                "unit_price": detail.unit_price,
                "item_discount": detail.item_discount,
                "sub_total": detail.sub_total
            }
            for detail in sale.sale_details
        ]
    )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
'''
@router.get("/sales/{sales_id}", response_model=SaleResponse)
async def get_sale(sales_id: int, db: Session = Depends(get_db)):
    repo = SaleRepository(db)
    sales = repo.get_sales(sales_id)
    if sales is None:
        raise HTTPException(status_code=404, detail="No sales recor found")
    return sales

@router.get("/sales/", response_model=list[SaleResponse])
async def get_all_sales(db: Session = Depends(get_db)):
    repo = SaleRepository(db)
    sales = repo.get_all_sales()
    if not sales: 
        raise HTTPException(status_code=404, detail="No sales record found")
    return sales
'''

@router.get("/sales/", response_model=list[SaleResponse])
async def get_sales(db: Session = Depends(get_db)):
    repo= SaleRepository(db)
    sales = repo.get_all_sales()
    # Convert SQLAlchemy models to Pydantic models
    return [
        SaleResponse(
            id=sale.id,
            sale_number=sale.sale_number,
            reference_number=sale.reference_number,
            description=sale.description,
            date=sale.date,
            customer_id=sale.customer_id,
            sale_by=sale.sale_by,
            details=[
                {
                    "id": detail.id,
                    "product_id": detail.product_id,
                    "quantity": detail.quantity,
                    "unit_price": detail.unit_price,
                    "item_discount": detail.item_discount,
                    "sub_total": detail.sub_total
                }
                for detail in sale.sale_details
            ]
        )
        for sale in sales
    ]

@router.get("/sales/{sale_id}", response_model=SaleResponse)
async def get_sale(sale_id: int, db: Session = Depends(get_db)):
    sale_repo = SaleRepository(db)
    sale = sale_repo.get_sales(sale_id)
    if sale is None:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    return SaleResponse(
        id=sale.id,
        sale_number=sale.sale_number,
        reference_number=sale.reference_number,
        description=sale.description,
        date=str(sale.date),
        customer_id=sale.customer_id,
        sale_by=sale.sale_by,
        details=[
            {
                "id": detail.id,
                "product_id": detail.product_id,
                "quantity": detail.quantity,
                "unit_price": detail.unit_price,
                "item_discount": detail.item_discount,
                "sub_total": detail.sub_total
            }
            for detail in sale.sale_details
        ]
    )
from datetime import date

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, StrictInt

import analytics
import db

app = FastAPI(
    title="Farsight: Fast Food Restaurant Sales Analytics",
    description="FastAPI CRUD API with pandas, numpy, matplotlib, and seaborn analytics.",
)


class SaleInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    product_name: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    quantity_sold: StrictInt = Field(..., gt=0)
    unit_price: float = Field(..., gt=0)
    sale_date: date


class SaleResponse(BaseModel):
    id: int
    product_name: str
    category: str
    quantity_sold: int
    unit_price: float
    sale_date: str


@app.get("/", status_code=status.HTTP_200_OK)
def root():
    return {
        "project": "Farsight: Fast Food Restaurant Sales Analytics",
        "docs": "/docs",
        "sales": "/sales",
        "report": "/reports/sales-summary",
        "chart": "/reports/sales-chart",
    }


@app.post(
    "/sales",
    response_model=SaleResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_sale_endpoint(payload: SaleInput):
    return db.create_sale(
        product_name=payload.product_name,
        category=payload.category,
        quantity_sold=payload.quantity_sold,
        unit_price=payload.unit_price,
        sale_date=payload.sale_date,
    )


@app.get(
    "/sales",
    response_model=list[SaleResponse],
    status_code=status.HTTP_200_OK,
)
def list_sales_endpoint():
    return db.get_all_sales()


@app.get(
    "/sales/{sale_id}",
    response_model=SaleResponse,
    status_code=status.HTTP_200_OK,
)
def get_sale_endpoint(sale_id: int):
    sale = db.get_sale_by_id(sale_id)
    if sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sale record with ID {sale_id} not found.",
        )
    return sale


@app.put(
    "/sales/{sale_id}",
    response_model=SaleResponse,
    status_code=status.HTTP_200_OK,
)
def update_sale_endpoint(sale_id: int, payload: SaleInput):
    updated = db.update_sale(
        sale_id=sale_id,
        product_name=payload.product_name,
        category=payload.category,
        quantity_sold=payload.quantity_sold,
        unit_price=payload.unit_price,
        sale_date=payload.sale_date,
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sale record with ID {sale_id} not found.",
        )
    return updated


@app.delete(
    "/sales/{sale_id}",
    status_code=status.HTTP_200_OK,
)
def delete_sale_endpoint(sale_id: int):
    deleted = db.delete_sale(sale_id)
    if deleted == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Sale record with ID {sale_id} not found.",
        )
    return {"deleted": 1}


@app.get(
    "/reports/sales-summary",
    status_code=status.HTTP_200_OK,
)
def sales_summary_report_endpoint():
    records = db.get_all_sales()
    return analytics.build_sales_report(records)


@app.get(
    "/reports/sales-chart",
    status_code=status.HTTP_200_OK,
    responses={200: {"content": {"image/png": {}}}},
)
def sales_chart_endpoint():
    records = db.get_all_sales()
    png_bytes = analytics.generate_sales_chart(records)
    return Response(content=png_bytes, media_type="image/png")

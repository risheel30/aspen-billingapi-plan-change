from fastapi import APIRouter, Depends, HTTPException

from billingapi import db
from billingapi.core.auth import get_current_user


router = APIRouter()


@router.get("/invoices/mine")
def list_my_invoices(current=Depends(get_current_user)):
    return [i for i in db.invoices.values() if i.user_id == current.id]


@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: str, current=Depends(get_current_user)):
    inv = db.invoices.get(invoice_id)
    if not inv:
        raise HTTPException(status_code=404, detail="invoice not found")
    if inv.user_id != current.id and current.role != "manager":
        raise HTTPException(status_code=403, detail="not your invoice")
    return inv

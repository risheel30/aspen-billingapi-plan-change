from fastapi import APIRouter, Depends, HTTPException

from billingapi import db
from billingapi.core.auth import get_current_user


router = APIRouter()


@router.get("/plans")
def list_plans(current=Depends(get_current_user)):
    return list(db.plans.values())


@router.get("/plans/{plan_id}")
def get_plan(plan_id: str, current=Depends(get_current_user)):
    plan = db.plans.get(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="plan not found")
    return plan

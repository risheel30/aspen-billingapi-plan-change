from datetime import date

from fastapi import APIRouter, Body, Depends, HTTPException

from billingapi import db
from billingapi.core.auth import get_current_user
from billingapi.services import subscription_service


router = APIRouter()


@router.post("/subscriptions")
def create_sub(payload: dict = Body(...), current=Depends(get_current_user)):
    plan_id = payload.get("plan_id")
    coupon = payload.get("coupon_code")
    trial = payload.get("trial_days", 0)
    today = date.today()

    sub, err = subscription_service.create_subscription(
        current.id, plan_id, today, coupon_code=coupon, trial_days=trial
    )
    if err:
        raise HTTPException(status_code=400, detail=err)
    return sub


@router.get("/subscriptions/mine")
def list_my_subs(current=Depends(get_current_user)):
    return [s for s in db.subscriptions.values() if s.user_id == current.id]


@router.get("/subscriptions/{sub_id}")
def get_sub(sub_id: str, current=Depends(get_current_user)):
    sub = db.subscriptions.get(sub_id)
    if not sub:
        raise HTTPException(status_code=404, detail="subscription not found")
    if sub.user_id != current.id and current.role != "manager":
        raise HTTPException(status_code=403, detail="not your subscription")
    return sub


@router.delete("/subscriptions/{sub_id}")
def cancel_sub(sub_id: str, current=Depends(get_current_user)):
    sub = db.subscriptions.get(sub_id)
    if not sub:
        raise HTTPException(status_code=404, detail="subscription not found")
    if sub.user_id != current.id and current.role != "manager":
        raise HTTPException(status_code=403, detail="not your subscription")
    today = date.today()
    sub, err = subscription_service.cancel_subscription(sub_id, today)
    if err:
        raise HTTPException(status_code=400, detail=err)
    return sub


@router.post("/subscriptions/{sub_id}/change-plan")
def change_plan(sub_id: str, payload: dict = Body(...), current=Depends(get_current_user)):
    new_plan_id = payload.get("new_plan_id")
    today = date.today()
    sub, err, code = subscription_service.change_plan(sub_id, new_plan_id, current, today)
    if err:
        raise HTTPException(status_code=code, detail=err)
    return sub

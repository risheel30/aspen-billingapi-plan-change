from fastapi import APIRouter, Depends, HTTPException

from billingapi import db
from billingapi.core.auth import get_current_user


router = APIRouter()


@router.get("/features/{feature_name}/check")
def check_feature(feature_name: str, current=Depends(get_current_user)):
    my_subs = [s for s in db.subscriptions.values() if s.user_id == current.id and s.status == "active"]
    if not my_subs:
        raise HTTPException(status_code=403, detail="no active subscription")
    sub = my_subs[0]
    plan = db.plans.get(sub.plan_id)
    if not plan:
        raise HTTPException(status_code=500, detail="plan missing")
    if feature_name not in plan.features:
        raise HTTPException(status_code=403, detail="feature not in plan")
    return {"feature": feature_name, "allowed": True}

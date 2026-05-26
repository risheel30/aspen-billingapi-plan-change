from datetime import date

from pydantic import BaseModel, Field


class Subscription(BaseModel):
    id: str
    user_id: str
    plan_id: str
    status: str
    current_period_start: date
    current_period_end: date
    trial_end: date | None = None
    coupon_code: str | None = None
    coupon_percent_off: int | None = None
    cancelled_at: date | None = None

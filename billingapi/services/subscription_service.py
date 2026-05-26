from datetime import date, timedelta

from billingapi import db
from billingapi.models.subscription import Subscription
from billingapi.services.billing_service import (
    compute_proration,
    days_left_in_period,
    make_proration_invoice,
)


def create_subscription(user_id, plan_id, today, coupon_code=None, trial_days=0):
    plan = db.plans.get(plan_id)
    if not plan:
        return None, "plan not found"

    period_end = today + timedelta(days=30 if plan.period == "monthly" else 365)

    coupon_off = None
    if coupon_code:
        coupon = db.coupons.get(coupon_code)
        if not coupon or not coupon.active:
            return None, "invalid coupon"
        coupon_off = coupon.percent_off

    trial_end = None
    if trial_days > 0:
        trial_end = today + timedelta(days=trial_days)

    sub = Subscription(
        id=db.new_id("sub"),
        user_id=user_id,
        plan_id=plan_id,
        status="active",
        current_period_start=today,
        current_period_end=period_end,
        trial_end=trial_end,
        coupon_code=coupon_code,
        coupon_percent_off=coupon_off,
    )
    db.subscriptions[sub.id] = sub
    return sub, None


def cancel_subscription(sub_id, today):
    sub = db.subscriptions.get(sub_id)
    if not sub:
        return None, "subscription not found"
    if sub.status == "cancelled":
        return sub, None
    sub.status = "cancelled"
    sub.cancelled_at = today
    return sub, None


def change_plan(sub_id, new_plan_id, caller, today):
    sub = db.subscriptions.get(sub_id)
    if not sub:
        return None, "subscription not found", 404

    if sub.user_id != caller.id and caller.role != "manager":
        return None, "not your subscription", 403

    new_plan = db.plans.get(new_plan_id)
    if not new_plan:
        return None, "plan not found", 400

    old_plan = db.plans[sub.plan_id]
    days_left = days_left_in_period(sub, today)

    amount = compute_proration(old_plan, new_plan, days_left, None)

    invoice = make_proration_invoice(
        sub, old_plan, new_plan, amount, today, "charge_now"
    )
    invoice.id = db.new_id("inv")
    invoice.user_id = caller.id
    db.invoices[invoice.id] = invoice

    sub.plan_id = new_plan_id
    return sub, None, 200

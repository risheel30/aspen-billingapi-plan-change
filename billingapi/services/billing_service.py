from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from billingapi.models.invoice import Invoice, InvoiceLine
from billingapi.models.plan import Plan
from billingapi.models.subscription import Subscription


PERIOD_DAYS = {"monthly": 30, "annual": 365}


def round_money(amount):
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def daily_rate(plan, coupon_off):
    price = Decimal(str(plan.price))
    if coupon_off:
        price = price * Decimal(100 - coupon_off) / Decimal(100)
    return price / Decimal(PERIOD_DAYS[plan.period])


def days_left_in_period(sub, today):
    if today >= sub.current_period_end:
        return 0
    return (sub.current_period_end - today).days


def compute_proration(old_plan, new_plan, days_left, coupon_off):
    if days_left <= 0:
        return Decimal("0.00")
    if old_plan.id == new_plan.id:
        return Decimal("0.00")

    old_daily = daily_rate(old_plan, coupon_off)
    new_daily = daily_rate(new_plan, coupon_off)

    credit = old_daily * Decimal(days_left)
    charge = new_daily * Decimal(days_left)
    return round_money(charge - credit)


def make_proration_invoice(sub, old_plan, new_plan, amount, today, apply_as):
    if amount > 0:
        direction = "upgrade"
    else:
        direction = "downgrade"

    desc = f"Plan change proration ({direction}): {old_plan.name} -> {new_plan.name}"
    line = InvoiceLine(description=desc, amount=amount)

    if apply_as == "charge_now":
        status = "paid"
        issued_at = datetime.combine(today, datetime.min.time())
    else:
        status = "pending"
        issued_at = datetime.combine(sub.current_period_end, datetime.min.time())

    return Invoice(
        user_id=sub.user_id,
        subscription_id=sub.id,
        amount=amount,
        status=status,
        issued_at=issued_at,
        lines=[line],
    )

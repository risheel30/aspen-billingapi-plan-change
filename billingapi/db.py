import uuid
from datetime import date, timedelta
from decimal import Decimal

from billingapi.models.coupon import Coupon
from billingapi.models.invoice import Invoice
from billingapi.models.plan import Plan
from billingapi.models.subscription import Subscription
from billingapi.models.user import User


users = {}
plans = {}
subscriptions = {}
invoices = {}
coupons = {}
sessions = {}


def reset():
    users.clear()
    plans.clear()
    subscriptions.clear()
    invoices.clear()
    coupons.clear()
    sessions.clear()
    seed()


def seed():
    risheel = User(id="risheel-uuid", email="risheel@example.com", name="Risheel", role="member")
    vaibhav = User(id="vaibhav-uuid", email="vaibhav@example.com", name="Vaibhav", role="member")
    akhil = User(id="akhil-uuid", email="akhil@example.com", name="Akhil", role="member")
    priya = User(id="priya-uuid", email="priya@example.com", name="Priya", role="manager")

    for u in (risheel, vaibhav, akhil, priya):
        users[u.id] = u
        sessions[f"token-{u.id}"] = u.id

    basic = Plan(
        id="plan-basic",
        name="Basic",
        price=Decimal("10.00"),
        period="monthly",
        features=["core"],
    )
    pro = Plan(
        id="plan-pro",
        name="Pro",
        price=Decimal("30.00"),
        period="monthly",
        features=["core", "analytics"],
    )
    enterprise = Plan(
        id="plan-enterprise",
        name="Enterprise",
        price=Decimal("100.00"),
        period="monthly",
        features=["core", "analytics", "sso", "priority_support"],
    )
    pro_annual = Plan(
        id="plan-pro-annual",
        name="Pro Annual",
        price=Decimal("300.00"),
        period="annual",
        features=["core", "analytics"],
    )

    for p in (basic, pro, enterprise, pro_annual):
        plans[p.id] = p

    half = Coupon(code="HALFOFF", percent_off=50)
    tenoff = Coupon(code="TENOFF", percent_off=10)
    coupons[half.code] = half
    coupons[tenoff.code] = tenoff


def new_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


seed()

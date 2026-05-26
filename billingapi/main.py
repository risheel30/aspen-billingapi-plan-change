from fastapi import FastAPI

from billingapi.api import features, invoices, plans, subscriptions


app = FastAPI()
app.include_router(plans.router)
app.include_router(subscriptions.router)
app.include_router(invoices.router)
app.include_router(features.router)


@app.get("/")
def root():
    return {"name": "billingapi", "status": "ok"}

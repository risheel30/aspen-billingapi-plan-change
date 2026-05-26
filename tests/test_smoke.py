def test_root_works(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["name"] == "billingapi"


def test_list_plans_needs_auth(client):
    r = client.get("/plans")
    assert r.status_code == 401


def test_list_plans_returns_four(client, auth_risheel):
    r = client.get("/plans", headers=auth_risheel)
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 4
    ids = [p["id"] for p in data]
    assert "plan-basic" in ids
    assert "plan-pro" in ids


def test_get_one_plan(client, auth_risheel):
    r = client.get("/plans/plan-pro", headers=auth_risheel)
    assert r.status_code == 200
    assert r.json()["name"] == "Pro"


def test_get_unknown_plan_404(client, auth_risheel):
    r = client.get("/plans/plan-zzz", headers=auth_risheel)
    assert r.status_code == 404


def test_create_subscription(client, auth_risheel):
    r = client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    assert r.status_code == 200
    sub = r.json()
    assert sub["user_id"] == "risheel-uuid"
    assert sub["plan_id"] == "plan-pro"
    assert sub["status"] == "active"


def test_create_subscription_with_coupon(client, auth_risheel):
    r = client.post(
        "/subscriptions",
        headers=auth_risheel,
        json={"plan_id": "plan-pro", "coupon_code": "HALFOFF"},
    )
    assert r.status_code == 200
    sub = r.json()
    assert sub["coupon_code"] == "HALFOFF"
    assert sub["coupon_percent_off"] == 50


def test_create_subscription_with_trial(client, auth_risheel):
    r = client.post(
        "/subscriptions",
        headers=auth_risheel,
        json={"plan_id": "plan-pro", "trial_days": 14},
    )
    assert r.status_code == 200
    sub = r.json()
    assert sub["trial_end"] is not None


def test_get_my_subscription(client, auth_risheel):
    c = client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    sub_id = c.json()["id"]

    r = client.get(f"/subscriptions/{sub_id}", headers=auth_risheel)
    assert r.status_code == 200


def test_list_my_subscriptions(client, auth_risheel):
    client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    r = client.get("/subscriptions/mine", headers=auth_risheel)
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_cannot_see_others_subscription(client, auth_risheel, auth_vaibhav):
    c = client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    sub_id = c.json()["id"]

    r = client.get(f"/subscriptions/{sub_id}", headers=auth_vaibhav)
    assert r.status_code == 403


def test_manager_can_see_any_subscription(client, auth_risheel, auth_priya):
    c = client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    sub_id = c.json()["id"]

    r = client.get(f"/subscriptions/{sub_id}", headers=auth_priya)
    assert r.status_code == 200


def test_cancel_subscription(client, auth_risheel):
    c = client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    sub_id = c.json()["id"]

    r = client.delete(f"/subscriptions/{sub_id}", headers=auth_risheel)
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_feature_check_with_active_sub(client, auth_risheel):
    client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-pro"})
    r = client.get("/features/analytics/check", headers=auth_risheel)
    assert r.status_code == 200
    assert r.json()["allowed"] is True


def test_feature_check_without_sub(client, auth_risheel):
    r = client.get("/features/analytics/check", headers=auth_risheel)
    assert r.status_code == 403


def test_feature_not_in_plan(client, auth_risheel):
    client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-basic"})
    r = client.get("/features/analytics/check", headers=auth_risheel)
    assert r.status_code == 403


def test_invoices_list_empty(client, auth_risheel):
    r = client.get("/invoices/mine", headers=auth_risheel)
    assert r.status_code == 200
    assert r.json() == []


def test_change_plan_endpoint_responds(client, auth_risheel):
    c = client.post("/subscriptions", headers=auth_risheel, json={"plan_id": "plan-basic"})
    sub_id = c.json()["id"]

    r = client.post(
        f"/subscriptions/{sub_id}/change-plan",
        headers=auth_risheel,
        json={"new_plan_id": "plan-pro"},
    )
    assert r.status_code == 200

from fastapi.testclient import TestClient


def _make_code(client: TestClient, **overrides) -> dict:
    payload = {"code": "SAVE10", "percent_off": 10, "active": True}
    payload.update(overrides)
    response = client.post("/discount-codes", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _order_payload(customer_id: int, product_id: int, **overrides) -> dict:
    payload = {
        "customer_id": customer_id,
        "items": [{"product_id": product_id, "quantity": 1}],
    }
    payload.update(overrides)
    return payload


def test_create_discount_code_returns_created_fields(client: TestClient) -> None:
    code = _make_code(client, percent_off=25)

    assert code["code"] == "SAVE10"
    assert code["percent_off"] == 25
    assert code["active"] is True


def test_create_duplicate_discount_code_returns_409(client: TestClient) -> None:
    _make_code(client)

    response = client.post("/discount-codes", json={"code": "SAVE10", "percent_off": 20})

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


def test_create_discount_code_with_out_of_range_percent_returns_422(
    client: TestClient,
) -> None:
    response = client.post("/discount-codes", json={"code": "TOO-MUCH", "percent_off": 75})

    assert response.status_code == 422


def test_order_applies_discount_before_tax(client: TestClient, make_product, make_customer) -> None:
    customer = make_customer()
    product = make_product(unit_price="100.00", stock_quantity=5)
    _make_code(client)

    response = client.post(
        "/orders", json=_order_payload(customer["id"], product["id"], discount_code="SAVE10")
    )

    assert response.status_code == 201
    order = response.json()
    assert order["subtotal"] == "100.00"
    assert order["discount_amount"] == "10.00"
    assert order["tax"] == "9.00"
    assert order["total"] == "99.00"


def test_order_without_discount_code_has_zero_discount(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product(unit_price="100.00", stock_quantity=5)

    order = client.post("/orders", json=_order_payload(customer["id"], product["id"])).json()

    assert order["discount_amount"] == "0.00"


def test_order_with_unknown_discount_code_returns_422(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product()

    response = client.post(
        "/orders", json=_order_payload(customer["id"], product["id"], discount_code="NOPE")
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "business_rule_violation"


def test_order_with_inactive_discount_code_returns_422(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product()
    _make_code(client, code="OLD10", active=False)

    response = client.post(
        "/orders", json=_order_payload(customer["id"], product["id"], discount_code="OLD10")
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "business_rule_violation"


def test_order_matches_discount_code_case_insensitively(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product(unit_price="100.00", stock_quantity=5)
    _make_code(client)

    order = client.post(
        "/orders", json=_order_payload(customer["id"], product["id"], discount_code="save10")
    ).json()

    assert order["discount_amount"] == "10.00"

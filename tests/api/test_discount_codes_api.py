from fastapi.testclient import TestClient


def create_discount_code(
    client: TestClient, code: str = "SAVE10", percent_off: int = 10, active: bool = True
) -> dict:
    """Create a discount code through the API and return its JSON body."""
    response = client.post(
        "/discount-codes",
        json={"code": code, "percent_off": percent_off, "active": active},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_create_discount_code(client: TestClient) -> None:
    response = client.post(
        "/discount-codes", json={"code": "SAVE10", "percent_off": 10, "active": True}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["code"] == "SAVE10"
    assert body["percent_off"] == 10
    assert body["active"] is True


def test_create_discount_code_rejects_duplicate(client: TestClient) -> None:
    create_discount_code(client, code="SAVE10")

    response = client.post(
        "/discount-codes", json={"code": "SAVE10", "percent_off": 20, "active": True}
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


def test_create_discount_code_rejects_percent_out_of_range(client: TestClient) -> None:
    for percent_off in (0, 51):
        response = client.post(
            "/discount-codes", json={"code": "SAVE10", "percent_off": percent_off}
        )
        assert response.status_code == 422


def test_place_order_applies_discount_before_tax(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product(unit_price="100.00", stock_quantity=5)
    create_discount_code(client, code="SAVE10", percent_off=10)

    response = client.post(
        "/orders",
        json={
            "customer_id": customer["id"],
            "items": [{"product_id": product["id"], "quantity": 1}],
            "discount_code": "SAVE10",
        },
    )

    assert response.status_code == 201
    order = response.json()
    assert order["subtotal"] == "100.00"
    assert order["discount_amount"] == "10.00"
    assert order["tax"] == "9.00"
    assert order["total"] == "99.00"


def test_place_order_rejects_unknown_discount_code(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product()

    response = client.post(
        "/orders",
        json={
            "customer_id": customer["id"],
            "items": [{"product_id": product["id"], "quantity": 1}],
            "discount_code": "NOPE",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "business_rule_violation"


def test_place_order_rejects_inactive_discount_code(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product()
    create_discount_code(client, code="SAVE10", active=False)

    response = client.post(
        "/orders",
        json={
            "customer_id": customer["id"],
            "items": [{"product_id": product["id"], "quantity": 1}],
            "discount_code": "SAVE10",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "business_rule_violation"


def test_discount_code_matching_is_case_insensitive(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product(unit_price="100.00", stock_quantity=5)
    create_discount_code(client, code="summer", percent_off=20)

    response = client.post(
        "/orders",
        json={
            "customer_id": customer["id"],
            "items": [{"product_id": product["id"], "quantity": 1}],
            "discount_code": "SuMmEr",
        },
    )

    assert response.status_code == 201
    assert response.json()["discount_amount"] == "20.00"

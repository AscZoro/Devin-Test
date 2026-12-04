from fastapi.testclient import TestClient


def test_place_order_prices_order_and_reduces_stock(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    mug = make_product(unit_price="8.00", stock_quantity=10)
    lamp = make_product(unit_price="42.00", stock_quantity=3)

    response = client.post(
        "/orders",
        json={
            "customer_id": customer["id"],
            "items": [
                {"product_id": mug["id"], "quantity": 4},
                {"product_id": lamp["id"], "quantity": 1},
            ],
        },
    )

    assert response.status_code == 201
    order = response.json()
    assert order["status"] == "PENDING"
    assert order["subtotal"] == "74.00"
    assert order["tax"] == "7.40"
    assert order["total"] == "81.40"
    assert len(order["items"]) == 2

    assert client.get(f"/products/{mug['id']}").json()["stock_quantity"] == 6
    assert client.get(f"/products/{lamp['id']}").json()["stock_quantity"] == 2


def test_place_order_records_sale_movement(client: TestClient, make_product, make_customer) -> None:
    customer = make_customer()
    product = make_product(stock_quantity=10)

    order = client.post(
        "/orders",
        json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 2}]},
    ).json()

    movement = client.get(f"/inventory/{product['id']}/movements").json()[0]
    assert movement["reason"] == "SALE"
    assert movement["change"] == -2
    assert movement["reference"] == f"order:{order['id']}"


def test_place_order_rejects_insufficient_stock(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product(stock_quantity=1)

    response = client.post(
        "/orders",
        json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 2}]},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "insufficient_stock"
    assert client.get(f"/products/{product['id']}").json()["stock_quantity"] == 1


def test_place_order_for_unknown_customer_returns_404(client: TestClient, make_product) -> None:
    product = make_product()

    response = client.post(
        "/orders", json={"customer_id": 999, "items": [{"product_id": product["id"], "quantity": 1}]}
    )

    assert response.status_code == 404


def test_order_status_follows_lifecycle(client: TestClient, make_product, make_customer) -> None:
    customer = make_customer()
    product = make_product()
    order = client.post(
        "/orders",
        json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
    ).json()

    paid = client.patch(f"/orders/{order['id']}/status", json={"status": "PAID"})
    shipped = client.patch(f"/orders/{order['id']}/status", json={"status": "SHIPPED"})

    assert paid.json()["status"] == "PAID"
    assert shipped.json()["status"] == "SHIPPED"


def test_order_status_rejects_skipping_payment(
    client: TestClient, make_product, make_customer
) -> None:
    customer = make_customer()
    product = make_product()
    order = client.post(
        "/orders",
        json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
    ).json()

    response = client.patch(f"/orders/{order['id']}/status", json={"status": "SHIPPED"})

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "invalid_state"


def test_list_orders_filters_by_customer(client: TestClient, make_product, make_customer) -> None:
    alice, bob = make_customer(), make_customer()
    product = make_product()
    for customer in (alice, alice, bob):
        client.post(
            "/orders",
            json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
        )

    body = client.get("/orders", params={"customer_id": alice["id"]}).json()

    assert body["total"] == 2
    assert all(o["customer_id"] == alice["id"] for o in body["items"])

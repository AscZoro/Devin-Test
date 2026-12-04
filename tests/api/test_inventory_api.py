from fastapi.testclient import TestClient


def test_restock_increases_stock_and_records_movement(client: TestClient, make_product) -> None:
    product = make_product(stock_quantity=5)

    response = client.post(
        f"/inventory/{product['id']}/adjustments",
        json={"change": 20, "reason": "RESTOCK", "reference": "PO-1001"},
    )

    assert response.status_code == 200
    assert response.json()["stock_quantity"] == 25

    movements = client.get(f"/inventory/{product['id']}/movements").json()
    assert movements[0]["change"] == 20
    assert movements[0]["reason"] == "RESTOCK"
    assert movements[0]["reference"] == "PO-1001"


def test_adjustment_cannot_make_stock_negative(client: TestClient, make_product) -> None:
    product = make_product(stock_quantity=3)

    response = client.post(
        f"/inventory/{product['id']}/adjustments", json={"change": -5, "reason": "ADJUSTMENT"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "business_rule_violation"


def test_adjustment_rejects_zero_change(client: TestClient, make_product) -> None:
    product = make_product()

    response = client.post(
        f"/inventory/{product['id']}/adjustments", json={"change": 0, "reason": "ADJUSTMENT"}
    )

    assert response.status_code == 422


def test_low_stock_lists_products_below_threshold(client: TestClient, make_product) -> None:
    make_product(sku="LOW-001", stock_quantity=2)
    make_product(sku="OK-001", stock_quantity=40)

    response = client.get("/inventory/low-stock", params={"threshold": 10})

    assert response.status_code == 200
    assert [p["sku"] for p in response.json()] == ["LOW-001"]

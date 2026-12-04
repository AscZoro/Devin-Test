from fastapi.testclient import TestClient


def test_create_product(client: TestClient) -> None:
    response = client.post(
        "/products",
        json={"sku": "MUG-001", "name": "Coffee mug", "category": "kitchen", "unit_price": "8.50"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["sku"] == "MUG-001"
    assert body["unit_price"] == "8.50"
    assert body["stock_quantity"] == 0
    assert body["is_active"] is True


def test_create_product_rejects_duplicate_sku(client: TestClient, make_product) -> None:
    make_product(sku="DUP-001")

    response = client.post(
        "/products",
        json={"sku": "DUP-001", "name": "Other", "category": "general", "unit_price": "1.00"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


def test_create_product_validates_price(client: TestClient) -> None:
    response = client.post(
        "/products",
        json={"sku": "BAD-001", "name": "Free", "category": "general", "unit_price": "0"},
    )

    assert response.status_code == 422


def test_get_missing_product_returns_404(client: TestClient) -> None:
    response = client.get("/products/999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_list_products_paginates(client: TestClient, make_product) -> None:
    for _ in range(5):
        make_product()

    response = client.get("/products", params={"limit": 2, "offset": 2})

    body = response.json()
    assert response.status_code == 200
    assert body["total"] == 5
    assert [p["sku"] for p in body["items"]] == ["SKU-0003", "SKU-0004"]


def test_list_products_filters_by_category(client: TestClient, make_product) -> None:
    make_product(category="kitchen")
    make_product(category="garden")

    body = client.get("/products", params={"category": "garden"}).json()

    assert body["total"] == 1
    assert body["items"][0]["category"] == "garden"


def test_update_product_price(client: TestClient, make_product) -> None:
    product = make_product(unit_price="10.00")

    response = client.patch(f"/products/{product['id']}", json={"unit_price": "12.25"})

    assert response.status_code == 200
    assert response.json()["unit_price"] == "12.25"


def test_inactive_products_are_hidden_by_default(client: TestClient, make_product) -> None:
    product = make_product()
    client.patch(f"/products/{product['id']}", json={"is_active": False})

    assert client.get("/products").json()["total"] == 0
    assert client.get("/products", params={"include_inactive": True}).json()["total"] == 1

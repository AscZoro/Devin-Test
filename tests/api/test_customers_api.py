from fastapi.testclient import TestClient


def test_register_customer_normalises_email(client: TestClient) -> None:
    response = client.post(
        "/customers", json={"email": "Ada.Lovelace@Example.com", "full_name": "Ada Lovelace"}
    )

    assert response.status_code == 201
    assert response.json()["email"] == "ada.lovelace@example.com"


def test_register_customer_rejects_duplicate_email(client: TestClient, make_customer) -> None:
    make_customer(email="sam@example.com")

    response = client.post("/customers", json={"email": "SAM@example.com", "full_name": "Sam"})

    assert response.status_code == 409

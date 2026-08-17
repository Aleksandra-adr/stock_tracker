from __future__ import annotations

import json

from app import storage


def test_empty_storefront_returns_empty_list(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


def test_create_and_get_product(client):
    created = client.post(
        "/products", json={"name": "Кружка", "price": 350, "description": "Белая"}
    )
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == "Кружка"
    assert body["price"] == 350.0
    assert body["description"] == "Белая"
    assert body["id"]

    fetched = client.get(f"/products/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == body


def test_create_missing_required_field(client):
    response = client.post("/products", json={"price": 10})
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "MISSING_FIELD"
    assert body["field"] == "name"


def test_create_unknown_field(client):
    response = client.post(
        "/products", json={"name": "X", "price": 10, "colour": "red"}
    )
    assert response.status_code == 400
    assert response.json()["code"] == "UNKNOWN_FIELD"


def test_put_unknown_field_rejected(client):
    created = client.post("/products", json={"name": "X", "price": 10}).json()
    response = client.put(
        f"/products/{created['id']}",
        json={"name": "Y", "price": 20, "description": None, "colour": "red"},
    )
    assert response.status_code == 400
    assert response.json()["code"] == "UNKNOWN_FIELD"


def test_create_name_too_long_rejected(client):
    response = client.post("/products", json={"name": "X" * 101, "price": 10})
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["field"] == "name"


def test_create_name_exactly_100_chars_accepted(client):
    response = client.post("/products", json={"name": "X" * 100, "price": 10})
    assert response.status_code == 201


def test_create_price_zero_or_negative_rejected(client):
    for bad_price in (0, -5):
        response = client.post("/products", json={"name": "X", "price": bad_price})
        assert response.status_code == 400
        body = response.json()
        assert body["code"] == "VALIDATION_ERROR"
        assert body["field"] == "price"


def test_create_price_rounds_extra_decimals(client):
    response = client.post("/products", json={"name": "X", "price": 10.126})
    assert response.status_code == 201
    assert response.json()["price"] == 10.13


def test_create_price_rounding_to_zero_rejected(client):
    # Регрессия: 0.001/0.004 округляются до 0.00 и должны отклоняться так же,
    # как явный ноль — находка независимого аудита (2026-08-17).
    for bad_price in (0.001, 0.004):
        response = client.post("/products", json={"name": "X", "price": bad_price})
        assert response.status_code == 400
        body = response.json()
        assert body["code"] == "VALIDATION_ERROR"
        assert body["field"] == "price"


def test_create_price_rounding_up_to_nonzero_accepted(client):
    # Граница в другую сторону: 0.005/0.006 округляются до 0.01 — валидны.
    for ok_price in (0.005, 0.006):
        response = client.post("/products", json={"name": "X", "price": ok_price})
        assert response.status_code == 201
        assert response.json()["price"] == 0.01


def test_create_name_empty_or_whitespace_rejected(client):
    for bad_name in ("", "   "):
        response = client.post("/products", json={"name": bad_name, "price": 10})
        assert response.status_code == 400
        body = response.json()
        assert body["code"] == "VALIDATION_ERROR"
        assert body["field"] == "name"


def test_get_nonexistent_product_404(client):
    response = client.get("/products/does-not-exist")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_put_full_replace_and_idempotent(client):
    created = client.post("/products", json={"name": "X", "price": 10}).json()
    body = {"name": "Y", "price": 20, "description": None}

    first = client.put(f"/products/{created['id']}", json=body)
    second = client.put(f"/products/{created['id']}", json=body)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()
    assert first.json()["name"] == "Y"
    assert first.json()["description"] is None


def test_put_missing_description_key_rejected(client):
    created = client.post("/products", json={"name": "X", "price": 10}).json()
    response = client.put(f"/products/{created['id']}", json={"name": "Y", "price": 20})
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "MISSING_FIELD"
    assert body["field"] == "description"


def test_put_nonexistent_404(client):
    response = client.put(
        "/products/does-not-exist",
        json={"name": "Y", "price": 20, "description": None},
    )
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_delete_product_then_404(client):
    created = client.post("/products", json={"name": "X", "price": 10}).json()

    deleted = client.delete(f"/products/{created['id']}")
    assert deleted.status_code == 204
    assert deleted.content == b""

    again = client.delete(f"/products/{created['id']}")
    assert again.status_code == 404
    assert again.json()["code"] == "NOT_FOUND"


def test_filter_by_price_range(client):
    for price in (10, 20, 30):
        client.post("/products", json={"name": f"P{price}", "price": price})

    response = client.get("/products", params={"min_price": 15, "max_price": 25})
    assert response.status_code == 200
    prices = [p["price"] for p in response.json()]
    assert prices == [20.0]


def test_sort_by_price_and_name(client):
    client.post("/products", json={"name": "B", "price": 20})
    client.post("/products", json={"name": "A", "price": 10})

    by_price = client.get("/products", params={"sort": "price_asc"}).json()
    assert [p["price"] for p in by_price] == [10.0, 20.0]

    by_name = client.get("/products", params={"sort": "name_desc"}).json()
    assert [p["name"] for p in by_name] == ["B", "A"]


def test_sort_invalid_value_rejected(client):
    response = client.get("/products", params={"sort": "unknown"})
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert response.json()["field"] == "sort"


def test_pagination_limit_offset(client):
    for i in range(5):
        client.post("/products", json={"name": f"P{i}", "price": i + 1})

    response = client.get("/products", params={"sort": "price_asc", "limit": 2, "offset": 1})
    assert response.status_code == 200
    prices = [p["price"] for p in response.json()]
    assert prices == [2.0, 3.0]


def test_pagination_invalid_limit_and_offset_rejected(client):
    for params in ({"limit": 0}, {"limit": 101}, {"offset": -1}):
        response = client.get("/products", params=params)
        assert response.status_code == 400
        assert response.json()["code"] == "VALIDATION_ERROR"


def test_offset_beyond_range_returns_empty_list(client):
    client.post("/products", json={"name": "X", "price": 10})
    response = client.get("/products", params={"offset": 100})
    assert response.status_code == 200
    assert response.json() == []


def test_duplicate_names_allowed(client):
    first = client.post("/products", json={"name": "Дубль", "price": 10})
    second = client.post("/products", json={"name": "Дубль", "price": 20})
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]


def test_atomic_write_leaves_no_tmp_file(client):
    client.post("/products", json={"name": "X", "price": 10})
    assert storage.STORAGE_PATH.exists()
    assert not storage.TMP_PATH.exists()


def test_corrupted_storage_returns_500(client):
    storage.STORAGE_PATH.write_text("{not valid json", encoding="utf-8")
    response = client.get("/products")
    assert response.status_code == 500
    assert response.json()["code"] == "STORAGE_CORRUPTED"

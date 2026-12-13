import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import app as flask_app
import database


@pytest.fixture
def client(tmp_path):
    test_db = str(tmp_path / "test_products.db")
    database.DB_PATH = test_db
    database.init_db(db_path=test_db)
    flask_app.app.config["TESTING"] = True
    with flask_app.app.test_client() as client:
        yield client


def test_pages_load(client):
    for route in ["/", "/dashboard", "/saved", "/compare", "/about", "/login", "/signup"]:
        res = client.get(route)
        assert res.status_code == 200


def test_process_product_and_details(client):
    res = client.post("/process", data={"product_url": "https://www.amazon.in/dp/B0TEST1234"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"B0TEST1234" in res.data


def test_search_filter_sort(client):
    res = client.get("/dashboard?q=Apple&availability=In+Stock&sort=price_asc")
    assert res.status_code == 200
    assert b"Apple AirPods Pro" in res.data


def test_exports(client):
    res_csv = client.get("/export/csv?scope=all")
    assert res_csv.status_code == 200
    res_xlsx = client.get("/export/xlsx?scope=filtered&q=Sony")
    assert res_xlsx.status_code == 200


def test_auth_signup_and_login(client):
    res = client.post("/signup", data={"username": "vedant", "email": "vedant@example.com", "password": "password123"}, follow_redirects=True)
    assert res.status_code == 200
    res_login = client.post("/login", data={"email": "vedant@example.com", "password": "password123"}, follow_redirects=True)
    assert res_login.status_code == 200
    assert b"Product Dashboard" in res_login.data

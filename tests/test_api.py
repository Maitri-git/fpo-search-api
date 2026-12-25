
from fastapi.testclient import TestClient
from app.main import app
import os
from dotenv import load_dotenv

load_dotenv()

client = TestClient(app)

TEST_HEADERS = {
    "X-API-Key": os.getenv("API_KEY")
}


def test_homepage():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "FPO Search API is running!"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_fpos():
    response = client.get("/fpos/?limit=5", headers=TEST_HEADERS)
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 100000
    assert data["limit"] == 5
    assert len(data["items"]) == 5


def test_invalid_sort_field():
    response = client.get(
        "/fpos/?sort_by=invalid_field", headers=TEST_HEADERS
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_invalid_order():
    response = client.get(
        "/fpos/?order=sideways", headers=TEST_HEADERS
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_invalid_member_range():
    response = client.get(
        "/fpos/?min_members=1000&max_members=100",
        headers=TEST_HEADERS
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_invalid_cursor():
    response = client.get(
        "/fpos/?cursor=not-a-valid-cursor",
        headers=TEST_HEADERS
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_full_text_search():
    response = client.get(
        "/fpos/?q=Mango&limit=10", headers=TEST_HEADERS
    )
    assert response.status_code == 200

    data = response.json()
    assert data["total"] > 0
    assert len(data["items"]) <= 10


def test_state_and_member_filter():
    response = client.get(
        "/fpos/?state=Gujarat&min_members=500&limit=10",
        headers=TEST_HEADERS
    )
    assert response.status_code == 200

    data = response.json()
    for item in data["items"]:
        assert item["state"] == "Gujarat"
        assert item["member_count"] >= 500


def test_ascending_sort():
    response = client.get(
        "/fpos/?sort_by=member_count&order=asc&limit=10",
        headers=TEST_HEADERS
    )
    assert response.status_code == 200

    items = response.json()["items"]
    member_counts = [item["member_count"] for item in items]
    assert member_counts == sorted(member_counts)


def test_cursor_pagination_no_duplicates():
    params = {
        "sort_by": "member_count",
        "order": "asc",
        "limit": 10
    }

    first = client.get(
        "/fpos/", params=params, headers=TEST_HEADERS
    )
    assert first.status_code == 200

    first_data = first.json()
    assert first_data["next_cursor"] is not None

    params["cursor"] = first_data["next_cursor"]

    second = client.get(
        "/fpos/", params=params, headers=TEST_HEADERS
    )
    assert second.status_code == 200

    first_ids = {item["id"] for item in first_data["items"]}
    second_ids = {item["id"] for item in second.json()["items"]}

    assert first_ids.isdisjoint(second_ids)


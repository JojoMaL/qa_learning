import pytest
import requests
from jsonschema import validate

USERS_API = "https://jsonplaceholder.typicode.com/users"
AUTH_API = "https://dummyjson.com/auth"

# Never wait forever for a server: fail the test after this many seconds
TIMEOUT = 10

# The shape every user returned by the API must have
USER_SCHEMA = {
    "type": "object",
    "required": ["id", "name", "username", "email", "address", "phone", "website", "company"],
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "username": {"type": "string"},
        "email": {"type": "string", "pattern": "^[^@]+@[^@]+$"},
        "address": {
            "type": "object",
            "required": ["street", "city", "zipcode", "geo"],
        },
        "phone": {"type": "string"},
        "website": {"type": "string"},
        "company": {"type": "object", "required": ["name"]},
    },
}


def assert_json(response):
    assert response.headers["Content-Type"].startswith("application/json")


@pytest.mark.smoke
@pytest.mark.api
def test_get_user():
    r = requests.get(f"{USERS_API}/1", timeout=TIMEOUT)

    assert r.status_code == 200
    assert_json(r)
    data = r.json()
    validate(instance=data, schema=USER_SCHEMA)
    assert data["id"] == 1
    assert data["name"] == "Leanne Graham"
    assert data["email"] == "Sincere@april.biz"


@pytest.mark.api
def test_list_users_all_match_schema():
    r = requests.get(USERS_API, timeout=TIMEOUT)

    assert r.status_code == 200
    users = r.json()
    assert len(users) == 10
    for user in users:
        validate(instance=user, schema=USER_SCHEMA)
    ids = [user["id"] for user in users]
    assert len(ids) == len(set(ids)), "user ids must be unique"


@pytest.mark.api
def test_get_user_not_found():
    r = requests.get(f"{USERS_API}/9999", timeout=TIMEOUT)

    assert r.status_code == 404
    assert_json(r)
    assert r.json() == {}


@pytest.mark.api
def test_create_user():
    r = requests.post(
        USERS_API,
        json={"name": "Jose", "email": "jose@example.com"},
        timeout=TIMEOUT,
    )

    assert r.status_code == 201
    assert_json(r)
    data = r.json()
    assert data["name"] == "Jose"
    assert data["email"] == "jose@example.com"
    assert isinstance(data["id"], int)


@pytest.mark.api
def test_create_user_without_email():
    r = requests.post(USERS_API, json={"name": "Jose"}, timeout=TIMEOUT)

    # JSONPlaceholder is a fake API: it accepts anything, so 201 is expected here.
    # A real API should reject a user without an email with 400.
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "Jose"
    assert "id" in data
    assert "email" not in data


@pytest.mark.api
def test_update_user_email_with_patch():
    original = requests.get(f"{USERS_API}/1", timeout=TIMEOUT).json()

    r = requests.patch(
        f"{USERS_API}/1",
        json={"email": "nuevo@example.com"},
        timeout=TIMEOUT,
    )

    assert r.status_code == 200
    data = r.json()
    assert data["email"] == "nuevo@example.com"
    # PATCH changes only the fields sent, everything else stays the same
    assert data["name"] == original["name"]
    assert data["username"] == original["username"]
    assert data["address"] == original["address"]


@pytest.mark.api
def test_replace_user_with_put(user_payload):
    r = requests.put(f"{USERS_API}/1", json=user_payload, timeout=TIMEOUT)

    assert r.status_code == 200
    data = r.json()
    validate(instance=data, schema=USER_SCHEMA)
    # PUT replaces the whole user, so the response must be exactly what was sent
    assert data == user_payload


@pytest.mark.api
def test_delete_user():
    r = requests.delete(f"{USERS_API}/1", timeout=TIMEOUT)

    assert r.status_code == 200
    assert r.json() == {}


@pytest.mark.api
def test_auth_me_without_token_is_rejected():
    r = requests.get(f"{AUTH_API}/me", timeout=TIMEOUT)

    assert r.status_code == 401


@pytest.mark.api
def test_auth_login_with_wrong_password_is_rejected():
    r = requests.post(
        f"{AUTH_API}/login",
        json={"username": "emilys", "password": "wrong"},
        timeout=TIMEOUT,
    )

    assert r.status_code == 400
    assert "accessToken" not in r.json()


@pytest.mark.smoke
@pytest.mark.api
def test_auth_me_with_token_returns_logged_user():
    r = requests.post(
        f"{AUTH_API}/login",
        json={"username": "emilys", "password": "emilyspass"},
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    token = r.json()["accessToken"]

    r = requests.get(
        f"{AUTH_API}/me",
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    )

    assert r.status_code == 200
    assert r.json()["username"] == "emilys"

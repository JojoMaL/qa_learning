import pytest


def login(username, password):
    if username == "admin" and password == "1234":
        return True
    return False


@pytest.mark.login
@pytest.mark.parametrize("username, password, expected", [
    ("admin", "1234", True),
    ("admin", "01234", False),
    ("pepe", "1234", False),
    ("", "1234", False),
    ("admin", "", False)
])
def test_login(username, password, expected):
    assert login(username, password) == expected


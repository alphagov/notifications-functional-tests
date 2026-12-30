import pytest
import requests

from config import config

BASIC_AUTH_PROTECTED_PATHS = [
    "/notifications/sms/receive/firetext",
    "/notifications/sms/receive/mmg",
    "/notifications/sms/mmg",
    "/notifications/sms/firetext",
]


@pytest.mark.parametrize("path", BASIC_AUTH_PROTECTED_PATHS)
def test_basic_auth_is_enforced(path):
    url = f"{config['notify_api_url']}{path}"
    response = requests.post(url, json={}, allow_redirects=False, timeout=10)

    assert response.status_code == 401, f"{url} returned {response.status_code} without credentials, expected 401"

    response = requests.get(
        url,
        auth=("invalid-username", "invalid-password"),
        json={},
        allow_redirects=False,
        timeout=10,
    )

    assert response.status_code == 403, f"{url} returned {response.status_code} with invalid credentials, expected 403"

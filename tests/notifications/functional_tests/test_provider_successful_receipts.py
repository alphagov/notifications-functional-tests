import time
from datetime import UTC, datetime

import jwt
import requests

from config import config

SMS_PROVIDERS = {"mmg", "firetext"}
RECEIPT_MAX_AGE_SECONDS = 3600


def _internal_api_client():
    token = jwt.encode(
        {
            "iss": config["api_auth"]["client_id"],
            "iat": int(time.time()),
        },
        config["api_auth"]["secret"],
        algorithm="HS256",
    )
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {token}"

    return session


def test_sms_providers_have_recent_successful_receipts():
    client = _internal_api_client()
    response = client.get(
        f"{config['notify_api_url']}/sms-provider-receipts",
    )
    response.raise_for_status()
    receipts = response.json()

    receipt_ages = {
        provider: (
            (datetime.now(UTC) - datetime.fromisoformat(receipts[provider])).total_seconds()
            if receipts.get(provider)
            else None
        )
        for provider in SMS_PROVIDERS
    }

    assert all(age is not None and 0 <= age <= RECEIPT_MAX_AGE_SECONDS for age in receipt_ages.values()), (
        f"SMS delivery receipts must not be older than {RECEIPT_MAX_AGE_SECONDS}s: {receipt_ages}"
    )

"""Decide whether an HTTP health endpoint reports a healthy service."""

import requests


def is_service_healthy(url, timeout=2):
    """Return True only if HTTP status is 200 and JSON status is healthy."""
    try:
        # Request the endpoint; do not wait indefinitely for network activity.
        response = requests.get(url, timeout=timeout)
    except requests.exceptions.RequestException:
        # A connection or timeout failure cannot prove the service is healthy.
        return False

    # Healthy only if HTTP status is 200 AND the JSON status is "healthy".
    if response.status_code != 200:
        return False
    try:
        data = response.json()
    except ValueError:
        return False
    return data.get("status") == "healthy"
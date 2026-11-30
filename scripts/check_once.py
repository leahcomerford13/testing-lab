"""Check the local health API once and report the outcome."""

from time import perf_counter

import requests

URL = "http://127.0.0.1:8765/api/health"


def main():
    start = perf_counter()
    try:
        # Always give a network request a timeout.
        response = requests.get(URL, timeout=2)
    except requests.exceptions.RequestException as error:
        print(f"Request failed: {error}")
        return 1

    elapsed = perf_counter() - start
    print(f"HTTP status: {response.status_code}; elapsed: {elapsed:.3f} s")

    # A 200 response is not enough; inspect the JSON service state too.
    data = response.json()
    print(f"Reported state: {data.get('status')}")
    if response.status_code == 200 and data.get("status") == "healthy":
        print("Service is healthy")
        return 0

    print("Service requires attention")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

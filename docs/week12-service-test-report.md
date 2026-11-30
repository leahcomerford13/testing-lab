# Week 12 service testing report

Project: Campus Status
Tester(s): Leah Comerford
Date: 30 November 2026
Python version: 3.12.5
Git branch or commit: week11-testing (Week 12 files not yet committed at time of testing)
Test target: local service on 127.0.0.1

## Purpose and scope

Check HTTP responses, JSON data and access rules for a local test service.
These tests do not establish the availability of a deployed service.

## Environment check

Baseline before Week 12 code: `python -m pytest -q` - 24 passed. Requests 2.34.2 installed (requirements.txt: `requests>=2.32,<3`).

## Test plan

| ID | Request and starting condition | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| H1 | GET /api/health | 200; JSON status healthy | 200; JSON status healthy | Pass |
| H2 | GET /api/health/unavailable | 503; JSON status unavailable | 503; JSON status unavailable | Pass |
| A1 | GET /api/admin without credentials | 401 | 401 | Pass |
| A2 | GET /api/admin with viewer credentials | 403 | 403 | Pass |

## Execution evidence

Manual request and observed response: Browser at http://127.0.0.1:8765/api/health showed {"service": "Campus Status", "status": "healthy", "checks": {"web": "ok", "database": "ok"}}. /api/health/unavailable showed {"status": "unavailable"}.

Test command and summary: `python -m pytest tests/test_local_api.py -v` - 4 passed, 0 failed
Useful response or failure details: No failures. The 503 response for /api/health/unavailable is the required result, so it counts as a pass.

## Findings and limitations

Defects found and actions taken: None in the local service. One defect was found in the monitoring function `is_service_healthy` (see Monitoring defect investigation) and corrected.
What was not tested: Deployed public service, real authentication, operator token (200).

## Monitoring checker tests

Function: is_service_healthy(url, timeout=2)
Requirements: M1-M4 in the Week 12 lab

| ID | Endpoint and starting condition | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| M-T1 | GET /api/health: 200, JSON healthy | Returns True (M1) | Returned True | Pass |
| M-T2 | GET /api/health/warning: 200, JSON degraded | Returns False (M2) | Original starter returned True (fail); after correction returned False | Pass after correction |
| M-T3 | GET /api/health/unavailable: 503, JSON unavailable | Returns False (M3) | Returned False | Pass |
| M-T4 | GET /api/does-not-exist: 404 | Returns False (M3) | Returned False | Pass |

The optional timeout test (M-T5, requirement M4) was not attempted, so M4 was not tested by an automated check.

### Monitoring defect investigation

Requirement checked: M2 (any JSON status other than healthy must return False, even with HTTP 200), and M1 (True only when HTTP 200 and JSON status is healthy).

Failed test and original actual result: `test_monitor_rejects_degraded_body` on /api/health/warning (HTTP 200, JSON {"status": "degraded"}). Expected False; actual True (`AssertionError: assert True is False`). The test failed against the starter.

Cause found: the final line of the starter, `return response.status_code == 200`, only checked the HTTP status code and never read the JSON "status" field, so a degraded service with HTTP 200 was treated as healthy.

Code correction: the function now returns True only when the HTTP status is 200 and the JSON status equals "healthy". It returns False for any other status or state, and also if the body is not valid JSON.

Result after correction: `test_monitor_rejects_degraded_body` passes, M-T1 (healthy) still passes (2 passed). The test is kept as a regression test.

### Final verification

Monitoring tests command and result: `python -m pytest tests/test_service_monitor.py -v` - 4 passed, 0 failed

Full-suite command and result: `python -m pytest -q` - 32 passed, 0 failed, no unresolved failures. No server was started manually.

Timing check: `python -m pytest tests/test_service_monitor.py --durations=3` - 4 passed in 0.92 s. Slowest: 0.49 s teardown (reported against the last test, likely the shared local server shutting down), 0.01 s call and 0.01 s setup for test_monitor_accepts_healthy_service. These are local timings only.




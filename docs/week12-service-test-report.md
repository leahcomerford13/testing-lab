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

<img width="679" height="95" alt="baseline-suite" src="https://github.com/user-attachments/assets/094de944-2907-4ef2-a8a5-8ec22f0a9d44" />

<img width="593" height="62" alt="requests-version png" src="https://github.com/user-attachments/assets/0e16cd57-20f0-4652-9cd8-d90b11816ad9" />

## Test plan

| ID | Request and starting condition | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| H1 | GET /api/health | 200; JSON status healthy | 200; JSON status healthy | Pass |
| H2 | GET /api/health/unavailable | 503; JSON status unavailable | 503; JSON status unavailable | Pass |
| A1 | GET /api/admin without credentials | 401 | 401 | Pass |
| A2 | GET /api/admin with viewer credentials | 403 | 403 | Pass |

## Execution evidence

Manual request and observed response: Browser at http://127.0.0.1:8765/api/health showed {"service": "Campus Status", "status": "healthy", "checks": {"web": "ok", "database": "ok"}}. /api/health/unavailable showed {"status": "unavailable"}.

<img width="889" height="175" alt="manual-health png" src="https://github.com/user-attachments/assets/66331ef4-c30b-49b5-9ae0-a018211b7103" />

<img width="896" height="208" alt="manual-unavailable png" src="https://github.com/user-attachments/assets/c74bd9d1-ea00-40c5-afd1-bc6865bf7873" />

Test command and summary: `python -m pytest tests/test_local_api.py -v` - 4 passed, 0 failed
Useful response or failure details: No failures. The 503 response for /api/health/unavailable is the required result, so it counts as a pass.

<img width="855" height="222" alt="local-api-tests png" src="https://github.com/user-attachments/assets/7da96ecc-2bad-448f-a286-db0aaee00215" />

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

<img width="996" height="169" alt="m-t1-pass png" src="https://github.com/user-attachments/assets/46470fa6-f67a-4b9f-84c2-60f495a6b271" />

### Monitoring defect investigation

Requirement checked: M2 (any JSON status other than healthy must return False, even with HTTP 200), and M1 (True only when HTTP 200 and JSON status is healthy).

Failed test and original actual result: `test_monitor_rejects_degraded_body` on /api/health/warning (HTTP 200, JSON {"status": "degraded"}). Expected False; actual True (`AssertionError: assert True is False`). The test failed against the starter.

<img width="1080" height="387" alt="m-t2-fail png" src="https://github.com/user-attachments/assets/1097f39c-0d7c-4356-8474-c1325a0329b6" />

Cause found: the final line of the starter, `return response.status_code == 200`, only checked the HTTP status code and never read the JSON "status" field, so a degraded service with HTTP 200 was treated as healthy.

Code correction: the function now returns True only when the HTTP status is 200 and the JSON status equals "healthy". It returns False for any other status or state, and also if the body is not valid JSON.

Result after correction: `test_monitor_rejects_degraded_body` passes, M-T1 (healthy) still passes (2 passed). The test is kept as a regression test.

<img width="1115" height="178" alt="m-t2-pass png" src="https://github.com/user-attachments/assets/cf48ba3a-b2fe-4b92-81d6-7a652805f2e6" />

### Final verification

Monitoring tests command and result: `python -m pytest tests/test_service_monitor.py -v` - 4 passed, 0 failed

<img width="1102" height="204" alt="monitor-tests-4-pass png" src="https://github.com/user-attachments/assets/b63ca518-e052-4d16-82af-d31cf990f2a3" />

Full-suite command and result: `python -m pytest -q` - 32 passed, 0 failed, no unresolved failures. No server was started manually.

<img width="1107" height="247" alt="full-suite-32-pass png" src="https://github.com/user-attachments/assets/96e67c75-c145-4abf-8d12-dac2ba40d169" />

Timing check: `python -m pytest tests/test_service_monitor.py --durations=3` - 4 passed in 0.92 s. Slowest: 0.49 s teardown (reported against the last test, likely the shared local server shutting down), 0.01 s call and 0.01 s setup for test_monitor_accepts_healthy_service. These are local timings only.

<img width="1110" height="203" alt="durations png" src="https://github.com/user-attachments/assets/f85e8267-aef9-48c3-9291-ccd6a425552c" />

<img width="825" height="254" alt="git-status png" src="https://github.com/user-attachments/assets/4d26c95b-2458-4038-8422-c744543dd971" />



Remaining checks not performed: These checks use a local service only; they do not prove that a deployed public service is reachable. The timeout case (M4), real credentials, redirects and non-JSON bodies from a real service were not tested.

![git status](images/git-status.png)

from scripts.service_monitor import is_service_healthy


def test_monitor_accepts_healthy_service(local_service_url):
    url = f"{local_service_url}/api/health"
    assert is_service_healthy(url) is True

def test_monitor_rejects_degraded_body(local_service_url):
    url = f"{local_service_url}/api/health/warning"
    assert is_service_healthy(url) is False

def test_monitor_rejects_unavailable_service(local_service_url):
    url = f"{local_service_url}/api/health/unavailable"
    assert is_service_healthy(url) is False

def test_monitor_rejects_unknown_path(local_service_url):
    url = f"{local_service_url}/api/does-not-exist"
    assert is_service_healthy(url) is False
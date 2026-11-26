from app.main import app


def test_index_returns_application_status():
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_health_endpoint_is_healthy():
    response = app.test_client().get("/healthz")

    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_metrics_endpoint_exposes_request_metrics():
    client = app.test_client()
    client.get("/healthz")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert b"ci_demo_http_requests_total" in response.data
    assert b'endpoint="health"' in response.data

import time

from flask import Flask, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

HTTP_REQUESTS = Counter(
    "ci_demo_http_requests",
    "Nombre de requetes HTTP traitees par l'application.",
    ["method", "endpoint", "status"],
)
HTTP_REQUEST_DURATION = Histogram(
    "ci_demo_http_request_duration_seconds",
    "Duree de traitement des requetes HTTP en secondes.",
    ["endpoint"],
)


@app.before_request
def start_request_timer():
    g.request_start_time = time.perf_counter()


@app.after_request
def record_request_metrics(response):
    if request.endpoint != "metrics":
        endpoint = request.endpoint or "not_found"
        HTTP_REQUESTS.labels(request.method, endpoint, str(response.status_code)).inc()
        HTTP_REQUEST_DURATION.labels(endpoint).observe(
            time.perf_counter() - g.request_start_time
        )
    return response


@app.get("/")
def index():
    return jsonify(
        application="ci-observabilite-demo",
        message="Application livree par Jenkins sur Kubernetes.",
        status="ok",
    )


@app.get("/healthz")
def health():
    return jsonify(status="healthy")


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

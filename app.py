"""Flask web application for the Python AWS CI/CD pipeline example."""

from __future__ import annotations

from datetime import datetime, timezone
import os
import platform

from flask import Flask, jsonify


APP_NAME = os.getenv("APP_NAME", "python-aws-cicd-pipeline")
app = Flask(__name__)


@app.route("/")
def home():
    """Return a minimal HTML status page."""
    environment = os.getenv("ENVIRONMENT", "development")
    return (
        "<!doctype html>"
        "<html lang=\"en\">"
        f"<head><meta charset=\"utf-8\"><title>{APP_NAME}</title></head>"
        "<body style=\"font-family: Arial, sans-serif; text-align: center; margin-top: 80px;\">"
        f"<h1>{APP_NAME}</h1>"
        f"<p>Environment: {environment}</p>"
        "<p>Health endpoint: <a href=\"/healthz\">/healthz</a> | "
        "Info endpoint: <a href=\"/api/info\">/api/info</a></p>"
        "</body></html>"
    )


@app.route("/healthz")
def healthz():
    """Return liveness/readiness status for probes and health checks."""
    return jsonify(
        {
            "status": "ok",
            "service": APP_NAME,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.route("/api/info")
def api_info():
    """Return basic non-sensitive runtime metadata."""
    return jsonify(
        {
            "service": APP_NAME,
            "environment": os.getenv("ENVIRONMENT", "development"),
            "python_version": platform.python_version(),
        }
    )


if __name__ == "__main__":
    # Development server only; use Gunicorn in containers and servers.
    port = int(os.getenv("PORT", "8080"))
    app.run(host="127.0.0.1", port=port)

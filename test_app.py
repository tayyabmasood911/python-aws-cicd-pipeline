"""Tests for Flask endpoints and repository CI/CD configuration safety."""

from __future__ import annotations

from pathlib import Path
import re

import yaml

from app import app


ROOT = Path(__file__).resolve().parent
EXPECTED_IMAGE = "ghcr.io/tayyabmasood911/python-aws-cicd-pipeline"


def test_home_page_returns_200():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"python-aws-cicd-pipeline" in response.data
    assert b"/healthz" in response.data


def test_healthz_endpoint_returns_ok_json():
    client = app.test_client()
    response = client.get("/healthz")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "ok"
    assert payload["service"] == "python-aws-cicd-pipeline"
    assert "timestamp" in payload


def test_api_info_endpoint_returns_metadata(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "staging")
    client = app.test_client()
    response = client.get("/api/info")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["service"] == "python-aws-cicd-pipeline"
    assert payload["environment"] == "staging"
    assert "python_version" in payload


def test_unknown_route_returns_404():
    client = app.test_client()
    response = client.get("/nonexistent")
    assert response.status_code == 404


def test_yaml_configs_are_valid():
    yaml_files = [
        ROOT / "buildspec.yml",
        ROOT / ".github" / "workflows" / "ci.yml",
        ROOT / "k8s" / "namespace.yaml",
        ROOT / "k8s" / "deployment.yaml",
        ROOT / "k8s" / "service.yaml",
        ROOT / "k8s" / "kustomization.yaml",
    ]
    for path in yaml_files:
        docs = [d for d in yaml.safe_load_all(path.read_text(encoding="utf-8")) if d is not None]
        assert docs, f"Expected valid YAML content in {path}"


def test_image_name_and_port_consistency():
    deployment = yaml.safe_load((ROOT / "k8s" / "deployment.yaml").read_text(encoding="utf-8"))
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    assert container["image"] == f"{EXPECTED_IMAGE}:latest"
    assert container["ports"][0]["containerPort"] == 8080
    assert container["livenessProbe"]["httpGet"]["path"] == "/healthz"
    assert container["readinessProbe"]["httpGet"]["path"] == "/healthz"
    assert container["securityContext"]["allowPrivilegeEscalation"] is False
    assert container["securityContext"]["readOnlyRootFilesystem"] is True

    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "EXPOSE 8080" in dockerfile
    assert "USER 10001:10001" in dockerfile
    assert "gunicorn" in dockerfile

    ci_text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert f"IMAGE_NAME: {EXPECTED_IMAGE}" in ci_text

    buildspec_text = (ROOT / "buildspec.yml").read_text(encoding="utf-8")
    assert f'IMAGE_NAME: "{EXPECTED_IMAGE}"' in buildspec_text


def test_no_hardcoded_public_ips_or_ssh_bypass():
    forbidden = [
        re.compile(r"13\.48\.83\.32"),
        re.compile(r"StrictHostKeyChecking\s+no"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ]
    skip_dirs = {".git", "__pycache__", ".pytest_cache"}
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in skip_dirs for part in path.parts):
            continue
        if path.name == "test_app.py":
            continue
        if path.suffix not in {".py", ".yml", ".yaml", ".sh", ".md", ".txt"} and path.name not in {
            "Dockerfile",
            "Makefile",
        }:
            continue
        content = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in forbidden:
            assert not pattern.search(content), f"Forbidden pattern {pattern.pattern} found in {path}"

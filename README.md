# Python AWS CI/CD Pipeline

<p align="center">
  <img src="docs/images/architecture-white.jpg" alt="Python AWS CI/CD Pipeline Architecture" width="100%" />
</p>

A minimal Flask web application paired with Gunicorn, pytest checks, a multi-stage non-root `Dockerfile`, starter Kubernetes manifests, an AWS CodeBuild `buildspec.yml`, and a GitHub Actions workflow using AWS OIDC and Systems Manager (SSM) instead of SSH keys.

> **Status & Honesty Note:** This repository is a CI/CD starter/example. Unit tests and static manifest/config checks pass locally. The AWS CodeBuild pipeline, SSM target instance, container registry publish, and Kubernetes manifests **have not been live-deployed** from this repository.

## Security Note (Important)

An earlier revision of `buildspec.yml` contained a hardcoded EC2 IP address, SSH key setup from Parameter Store, and disabled SSH host key verification. Those have been **removed**.

- Never commit public IPs, SSH private keys, or static AWS access keys.
- Use **IAM roles / GitHub Actions OIDC** (`aws-actions/configure-aws-credentials@v4`) for short-lived credentials.
- Store environment-specific targets (instance IDs, hosts, cluster names) in **AWS Systems Manager Parameter Store** or GitHub repository variables.
- Prefer **AWS Systems Manager (SSM) Run Command**, **ECS**, or **EKS** over direct SSH deployments. If you ever had an EC2 host tied to an old committed IP or key, rotate the key pair and restrict security group rules.

## What Is Included

- **`app.py`**: Flask service exposing `/`, `/healthz`, and `/api/info`. Uses Gunicorn for container/server execution (local `python app.py` binds to `127.0.0.1:8080`).
- **`requirements.txt`**: Pinned `flask`, `gunicorn`, `pytest`, and `pyyaml`.
- **`test_app.py`**: Pytest tests covering HTTP routes/status codes, YAML validity, image/port consistency, and static checks preventing hardcoded IPs, keys, or disabled SSH host key verification.
- **`start_server.sh`**: Gunicorn startup script configured via environment variables (`APP_DIR`, `HOST`, `PORT`, `WORKERS`, `PID_FILE`) with no `sudo apt` or privileged port 80 usage.
- **`Dockerfile` & `.dockerignore`**: Multi-stage `python:3.12-slim` image running Gunicorn as non-root user `10001:10001` on port `8080`, with a `HEALTHCHECK` against `/healthz`.
- **`k8s/`**: Namespace (`python-aws-cicd` with restricted Pod Security labels), Deployment (`ghcr.io/tayyabmasood911/python-aws-cicd-pipeline:latest`, non-root securityContext, read-only root filesystem, `/healthz` probes), ClusterIP Service, and `kustomization.yaml`.
- **`buildspec.yml`**: AWS CodeBuild spec that installs deps, runs `py_compile` + `pytest`, builds the Docker image, and optionally triggers an SSM Run Command deployment when `DEPLOY_MODE=ssm` and `/python-aws-cicd/deploy_instance_id` is configured in Parameter Store.
- **`.github/workflows/ci.yml`**: Runs syntax check, `flake8`, `pytest -v`, `docker build`, and an optional `deploy-aws` job gated on `github.event_name == 'push' && github.ref == 'refs/heads/master' && vars.ENABLE_AWS_DEPLOY == 'true'` using OIDC + SSM.

## Repository Structure

```text
.
|-- .github/workflows/
|   `-- ci.yml               # GitHub Actions CI & optional OIDC/SSM deploy
|-- docs/images/             # Architecture diagrams
|-- k8s/
|   |-- deployment.yaml
|   |-- namespace.yaml
|   `-- service.yaml
|-- .dockerignore
|-- .gitignore
|-- app.py                   # Flask app (/, /healthz, /api/info)
|-- buildspec.yml            # AWS CodeBuild spec (no SSH keys or hardcoded IPs)
|-- Dockerfile               # Multi-stage non-root Gunicorn image
|-- LICENSE
|-- Makefile
|-- README.md
|-- requirements.txt
|-- start_server.sh          # Gunicorn launcher
`-- test_app.py              # Endpoint & config safety tests
```

## Quick Start

### Prerequisites
- Python `>= 3.12`
- Docker Engine (optional, for container builds)
- `kubectl` (optional, for client dry-run manifest checks)

### Local Commands

```bash
# 1. Clone the repository
git clone https://github.com/tayyabmasood911/python-aws-cicd-pipeline.git
cd python-aws-cicd-pipeline

# 2. Install dependencies
make install

# 3. Run syntax check and pytest
make lint
make test

# 4. Run locally on http://127.0.0.1:8080
make run

# 5. Build Docker image
make docker-build

# 6. Validate Kubernetes manifests and tests
make validate
```

## Optional AWS Deployment Setup

### GitHub Actions (OIDC + SSM)
1. Create an IAM role trusted by GitHub OIDC (`token.actions.githubusercontent.com`) scoped to this repository with permission to call `ssm:SendCommand` on the target instance(s).
2. Add repository secret `AWS_DEPLOY_ROLE_ARN`.
3. Add repository variables `ENABLE_AWS_DEPLOY=true` and `DEPLOY_INSTANCE_ID=<your-instance-id>`.

### AWS CodeBuild (`buildspec.yml`)
1. Create SSM Parameter Store entries `/python-aws-cicd/deploy_host` and `/python-aws-cicd/deploy_instance_id` (or adjust `buildspec.yml` to deploy to ECS/EKS).
2. Set `DEPLOY_MODE=ssm` on the CodeBuild project when ready to trigger deployments.

## Author

**Tayyab Masood**  
- GitHub: [@tayyabmasood911](https://github.com/tayyabmasood911)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

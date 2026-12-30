PYTHON ?= python
IMAGE_NAME ?= ghcr.io/tayyabmasood911/python-aws-cicd-pipeline
IMAGE_TAG ?= latest

.PHONY: help install lint test run docker-build validate clean

help:
	@echo "Available targets:"
	@echo "  make install       - Install Python dependencies"
	@echo "  make lint          - Check Python syntax"
	@echo "  make test          - Run pytest suite (endpoints + config checks)"
	@echo "  make run           - Run Flask app locally on port 8080"
	@echo "  make docker-build  - Build multi-stage Docker image"
	@echo "  make validate      - Run lint, test, and Kubernetes Kustomize render check"
	@echo "  make clean         - Remove local Python cache files"

install:
	$(PYTHON) -m pip install -r requirements.txt

lint:
	$(PYTHON) -m py_compile app.py test_app.py

test:
	pytest -v

run:
	$(PYTHON) app.py

docker-build:
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

validate: lint test
	kubectl kustomize k8s/ > /dev/null

clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('__pycache__')]; [shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('.pytest_cache')]"

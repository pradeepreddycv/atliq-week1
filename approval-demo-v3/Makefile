.PHONY: install lock test validate run eval docker

PY ?= python

install:
	$(PY) -m pip install -r requirements.lock
	$(PY) -m pip install -e ".[dev]"

lock:
	uv pip compile pyproject.toml --generate-hashes -o requirements.lock

test:
	$(PY) -m pytest

validate:
	atliq spec validate spec/agent.yaml

run:
	PYTHONPATH=src atliq run approval_demo.agent:agent --input '$(INPUT)'

eval:
	PYTHONPATH=src atliq eval tests/evals/dataset.jsonl --target approval_demo.agent:agent

docker:
	docker compose build

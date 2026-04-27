# Avatare AI Toolkit - University Admission Backend

## UV environment setup

```bash
curl -Ls https://astral.sh/uv/install.sh | sh
pip install uv
uv venv
source .venv/bin/activate
uv sync
```

## Add a new library

```bash
uv add <package-name>
```

## Run API

```bash
uv run uvicorn main:app --reload
```

## Alembic quick start

```bash
uv run alembic revision --autogenerate -m "init"
uv run alembic upgrade head
```

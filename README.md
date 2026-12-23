# Automated ETL Pipeline

# Commands
```bash
# Creates an isolated Python virtual environment in a folder named ".venv"
python3 -m venv .venv

# Activates the virtual environment in the current shell
source .venv/bin/activate

# Installs the "requests" (HTTP) and "pandas" packages into .venv
python -m pip install requests pandas

# Exports all installed packages and exact versions to requirements.txt
python -m pip freeze > requirements.txt

# Install FastAPI + Postgres + ETL dependencies
python -m pip install --upgrade pip
python -m pip install "fastapi[standard]" sqlalchemy "psycopg[binary]" httpx pydantic-settings apscheduler

# Update requirements.txt
python -m pip freeze > requirements.txt

# Add imports
python -c "import fastapi, sqlalchemy, psycopg, httpx, pydantic_settings, apscheduler; print('OK')"
```

## How to use this project
1. Copy the .env-example file and update variables

```bash
cp .env-example .env
```

2. Run PostgreSQL in Docker

```bash
docker compose up -d
```

## Run project

```bash
uvicorn app.main:app --reload
```
FROM python:3.13-slim

WORKDIR /workspace/backend
RUN python -m pip install --no-cache-dir poetry==2.5.3
COPY backend/pyproject.toml backend/poetry.lock ./
RUN poetry config virtualenvs.create false && poetry install --only main --no-root
COPY backend/app ./app
COPY backend/engine ./engine
EXPOSE 8000
CMD ["poetry", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

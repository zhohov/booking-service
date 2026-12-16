FROM python:3.15-slim

WORKDIR /app

RUN pip install --no-cache-dir poetry==2.5.2

COPY pyproject.toml poetry.lock ./
ARG POETRY_GROUPS=main
RUN POETRY_VIRTUALENVS_CREATE=false poetry install --only "$POETRY_GROUPS" --no-root

COPY src ./src

EXPOSE 8000

CMD ["python", "-m", "src.main"]

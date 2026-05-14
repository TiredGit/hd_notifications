FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /notifications

COPY uv.lock pyproject.toml ./
RUN uv sync --frozen

COPY ./app ./app
COPY ./migrations ./migrations
COPY alembic.ini ./
COPY .env ./
COPY ./certs ./certs
COPY entrypoint.sh ./

RUN chmod +x /notifications/entrypoint.sh

ENTRYPOINT ["/notifications/entrypoint.sh"]
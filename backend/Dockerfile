FROM python:3.12.6-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

COPY pyproject.toml ./
RUN uv sync --no-install-project --no-dev

COPY src ./src

EXPOSE 8090

CMD ["uv", "run", "--no-sync", "src/main.py"]

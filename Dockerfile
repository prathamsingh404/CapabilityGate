FROM ghcr.io/astral-sh/uv:0.12.7 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock LICENSE ./
COPY src src
RUN uv sync --locked --no-dev --no-editable && useradd --create-home gate
USER gate
WORKDIR /home/gate
ENTRYPOINT ["/app/.venv/bin/cg"]
CMD ["demo"]

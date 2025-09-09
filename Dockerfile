FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIPX_HOME=/opt/pipx \
    PIPX_BIN_DIR=/opt/pipx/bin \
    PATH="/opt/pipx/bin:$PATH"

# Instala dependencias del sistema necesarias
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libmariadb-dev-compat \
    pkg-config \
    python3-pip \
    python3-venv \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir pipx && pipx ensurepath

RUN pipx install poetry

RUN poetry --version

WORKDIR /app

COPY pyproject.toml poetry.lock /app/

COPY . /app/

RUN poetry install --no-interaction --no-root && poetry show
RUN apt-get update && apt-get install -y \
    ffmpeg \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN poetry run uvicorn --help
EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "config.asgi:application", "--host", "0.0.0.0", "--port", "8001"]

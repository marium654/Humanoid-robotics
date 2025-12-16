FROM ghcr.io/astral-sh/uv:python-3.11-bookworm-slim

WORKDIR /app

# Copy pyproject.toml and uv.lock first to leverage Docker layer caching
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen-lockfile --no-install-project

# Copy the rest of the application
COPY . .

# Install the project
RUN uv sync --frozen-lockfile

# Expose port
EXPOSE 8000

# Run the application
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
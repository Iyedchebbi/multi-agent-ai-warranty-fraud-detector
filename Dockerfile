# 1. Python 3.14
FROM python:3.14-slim

# 2. Working directory
WORKDIR /app

# 3. Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 4. Configure virtual environment
ENV UV_PROJECT_ENVIRONMENT=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"

# 5. Copy dependency files
COPY pyproject.toml uv.lock ./

# 6. Install dependencies WITHOUT installing the project
RUN uv sync --frozen --no-dev --no-install-project

# 7. Copy project files
COPY . .

# 8. Expose Streamlit port
EXPOSE 8501

# 9. Start Streamlit (respect Render's PORT env var, defaulting to 8501)
CMD ["sh", "-c", "streamlit run app.py --server.port=${PORT:-8501} --server.address=0.0.0.0 --server.headless=true"]

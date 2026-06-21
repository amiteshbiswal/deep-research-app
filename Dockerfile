FROM python:3.13-slim

# Install uv for fast, reliable package installations
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Copy lockfiles first to leverage Docker build cache
COPY pyproject.toml uv.lock ./

# Sync dependencies (frozen)
RUN uv sync --frozen --no-cache

# Copy the rest of the application files
COPY . .

# Expose the default Hugging Face Spaces port
EXPOSE 7860

# Run Chainlit using the synced virtual environment
CMD ["uv", "run", "chainlit", "run", "chainlit_app.py", "--host", "0.0.0.0", "--port", "7860", "--headless"]


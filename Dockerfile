FROM python:3.13-slim

# Install uv for fast, reliable package installations
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Create a non-root user with UID 1000 (Hugging Face Spaces default UID)
RUN useradd -m -u 1000 user

# Set environment variables
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:/app/.venv/bin:$PATH

# Set working directory
WORKDIR /app

# Ensure the /app directory is owned by the non-root user
RUN chown user:user /app

# Switch to the non-root user
USER user

# Copy lockfiles first to leverage Docker build cache
COPY --chown=user:user pyproject.toml uv.lock ./

# Sync dependencies (frozen)
RUN uv sync --frozen --no-cache

# Copy the rest of the application files
COPY --chown=user:user . .

# Expose the default Hugging Face Spaces port
EXPOSE 7860

# Run Chainlit using the synced virtual environment
CMD ["uv", "run", "chainlit", "run", "chainlit_app.py", "--host", "0.0.0.0", "--port", "7860", "--headless"]


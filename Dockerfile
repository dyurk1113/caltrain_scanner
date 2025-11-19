FROM python:3.11-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Set working directory
WORKDIR /app

# Copy application code
COPY . .

# Install dependencies
# --system installs into the system python, avoiding the need for a virtualenv in the container
RUN uv sync

# Run the application
CMD ["uv", "run", "main.py"]

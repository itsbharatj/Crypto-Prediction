# Use a Python image from Docker Hub
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim


# Install uv - the fast Python package installer
# We use the official installation script from GitHub
# RUN pip install uv

# Install the project into `/app`
WORKDIR /app

# Enable bytecode compilation for faster startup
ENV UV_COMPILE_BYTECODE=1

# Copy from the cache instead of linking since it's a mounted volume
ENV UV_LINK_MODE=copy

# Copy the services directory first for better layer caching
COPY services /app/services

# Copy the dependency files needed by uv
COPY pyproject.toml uv.lock ./

# Install the project's dependencies using the lockfile and settings
# --frozen: Use exact versions from lockfile without updating
# --no-install-project: Don't install the project itself yet, just dependencies  
# --no-dev: Skip development dependencies for production
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Then, add the rest of the project source code and install it
# Installing separately from its dependencies allows optimal layer caching
ADD . /app

# Now install the project itself with its dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# Place executables in the environment at the front of the path
ENV PATH="/app/.venv/bin:$PATH"

# Reset the entrypoint, don't invoke `uv`
ENTRYPOINT []

# Run the main application using uv
CMD ["uv", "run", "/app/services/candles/src/candles/main.py"]

# If you want to debug the file system, uncomment the line below
# This will keep the container running and allow you to exec into it
# CMD ["/bin/bash", "-c", "sleep 999999"]
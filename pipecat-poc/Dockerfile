# Pipecat Cloud Spanish Tutor - Dockerfile
# Uses official Pipecat base image for optimized deployment

FROM dailyco/pipecat-base:latest-py3.12

# Enable bytecode compilation for faster startup
ENV UV_COMPILE_BYTECODE=1

# Copy from cache instead of linking (for mounted volumes)
ENV UV_LINK_MODE=copy

# Log available features on startup (optional, for debugging)
# ENV PCC_LOG_FEATURES_SUMMARY=true

# Install project dependencies using uv lockfile
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# Copy the bot code (MUST be named bot.py)
COPY ./bot.py bot.py

# Note: No CMD needed - base image handles running bot.py automatically

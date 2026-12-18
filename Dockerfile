# syntax=docker/dockerfile:1

# Stage 1: Base build stage
FROM python:3.14-slim-bookworm AS builder

# uv binary (pin a version for reproducible builds; bump as needed)
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /uvx /usr/local/bin/

WORKDIR /app

# Set environment variables to optimize Python / uv
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# Create the virtualenv that will be copied into the production stage.
# Both stages use the same base image (python:3.14-slim-bookworm), so the
# interpreter path the venv points at (/usr/local/bin/python3.14) is identical.
RUN uv venv /opt/venv

# Install dependencies first for caching benefit.
# The cache mount keeps downloaded wheels (torch, CUDA libs, etc.) between
# builds, even when requirements.txt changes.
COPY requirements.txt /app/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install -r requirements.txt

# No model weights are baked into the image. All locally-run models
# (EasyOCR, MinerU, Docling, HuggingFace NER + embedding models) live in a
# shared model store that docker-compose bind-mounts at /app/model-store
# (CHAVI_MODEL_STORE); `manage.py prefetch_models` downloads them once on
# first run (see entrypoint.docker.sh). An optional HF_TOKEN in the
# environment is used for HuggingFace downloads (blank = anonymous).
# This keeps the image slim and makes every worker share ONE copy of each
# model instead of the image carrying them (and no per-container copies).

# X11/GL system libraries required by OpenCV (`import cv2`). EasyOCR and
# Docling's rapidocr OCR engine both need them at runtime. The
# python:slim base image ships none of these; without them the import
# fails with "libxcb.so.1: cannot open shared object file".
# libgl1/libglib2.0-0 are also listed in the production stage's apt install.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
        libxcb1 \
        libx11-6 \
        libxext6 \
        libxrender1 \
    && \
    rm -rf /var/lib/apt/lists/*

# Stage 2: Production stage
FROM python:3.14-slim-bookworm

RUN useradd -m -r appuser && \
    mkdir /app && \
    chown -R appuser /app

# Install system packages required by pytesseract / Presidio / pydicom
# tesseract-ocr: OCR engine; poppler-utils: pdftoppm (pdf2image PDF→image rendering)
# libgl1/libglib2.0-0/libxcb1/libx11-6/libxext6/libxrender1: OpenCV (cv2)
# system libraries — needed by EasyOCR (deid pixel-scrubbing) and by Docling's
# rapidocr OCR engine; without libxcb1 `import cv2` fails in the slim image.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        tesseract-ocr \
        poppler-utils \
        libgl1 \
        libglib2.0-0 \
        libxcb1 \
        libx11-6 \
        libxext6 \
        libxrender1 \
    && \
    rm -rf /var/lib/apt/lists/*

# Copy the virtualenv (all Python dependencies) from the builder stage.
# Same path as in the builder, so shebangs and the interpreter symlink stay valid.
COPY --from=builder /opt/venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# Model store: docker-compose bind-mounts the host's ./model-store here.
# chavi_client/settings.py derives the per-engine stores from this
# (CHAVI_MODEL_STORE/easyocr, /mineru, /docling, /hf) and sets
# DEID_EASYOCR_MODEL_STORE, MINERU_HOME, DOCLING_CACHE_DIR and HF_HOME for
# the process; `manage.py prefetch_models` populates it on first run.
ENV CHAVI_MODEL_STORE=/app/model-store
# MinerU's small-model backend: 'onnx' (default) runs the basic tier on CPU,
# which works in every container. Set to 'torch' on GPU-reserved workers to
# use CUDA (the torch build in requirements.txt must match the GPU arch).
ENV MINERU_MODEL_SMALL_BACKEND=onnx

# Set the working directory
WORKDIR /app

# Copy application code and config files
COPY --chown=appuser:appuser . .
COPY --chown=appuser:appuser gunicorn.conf.py /app/gunicorn.conf.py

# Set environment variables to optimize Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Make entry file and scripts executable (before switching user)
RUN chmod +x /app/entrypoint.docker.sh && \
    chmod +x /app/scripts/diagnose-migrations.sh && \
    chmod +x /app/scripts/repair-migrations.sh

# Switch to non-root user
USER appuser

# Expose the application port
EXPOSE 8000

# Start the application using the entrypoint script
CMD ["/app/entrypoint.docker.sh"]
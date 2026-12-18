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

# Pre-download the EasyOCR detection + recognition weights into a dedicated,
# on-prem model store so the deid pipeline can use them offline at runtime
# instead of hitting storage.googleapis.com (which is blocked on many
# corporates' proxies). Runs in the builder stage: the download happens
# exactly once per layer, is cached by Docker, and the runtime image only
# receives the finished files. If the build host has no internet the build
# fails fast here (with a clear error) rather than every deid job failing
# at runtime. Uses EasyOCR's own download+unzip+md5-check so the files are
# byte-identical to what the runtime verifies against.
ENV EASYOCR_MODEL_STORE=/opt/easyocr-model
RUN mkdir -p "$EASYOCR_MODEL_STORE" && \
    python - <<'PY'
import os
import time
import urllib.request
from zipfile import ZipFile

# EasyOCR ships its weights as GitHub release zips (github.com/JaidedAI/...).
# CI hosts have variable egress — retry each download a few times with
# backoff, verify the archive before unzipping, and fail with a message that
# names the exact URL (so the next failure is diagnosable from the log).
import hashlib

URLS = [
    ("craft_mlt_25k.pth",
     "https://github.com/JaidedAI/EasyOCR/releases/download/pre-v1.1.6/craft_mlt_25k.zip",
     "2f8227d2def4037cdb3b34389dcf9ec1"),
    ("english_g2.pth",
     "https://github.com/JaidedAI/EasyOCR/releases/download/v1.3/english_g2.zip",
     "5864788e1821be9e454ec108d61b887d"),
]

store = os.environ["EASYOCR_MODEL_STORE"]
for filename, url, md5 in URLS:
    dest = os.path.join(store, filename)
    if os.path.isfile(dest):
        continue
    last_err = None
    for attempt in range(1, 5):
        try:
            tmp = os.path.join(store, f".tmp-{filename}")
            urllib.request.urlretrieve(url, tmp)
            with ZipFile(tmp) as z:
                # fail fast on a truncated/corrupt download before unzipping
                bad = z.testzip()
                assert bad is None, f"corrupt zip member {bad}"
                z.extract(filename, store)
            os.remove(tmp)
            break
        except Exception as e:
            last_err = e
            print(f"download attempt {attempt}/4 failed for {filename}: {e}")
            time.sleep(5 * attempt)
    else:
        raise SystemExit(
            f"easyocr model download failed after 4 attempts: {filename} from {url} "
            f"(last error: {last_err}). Re-run the build or set up a proxy. "
            f"The runtime falls back to Tesseract OCR if this store is missing, "
            f"but EasyOCR is the preferred engine."
        )
    with open(dest, "rb") as f:
        got = hashlib.md5(f.read()).hexdigest()
    assert got == md5, f"md5 mismatch {dest}: {got} != {md5}"
    print(f"seeded {filename} ({os.path.getsize(dest)} bytes)")
print("easyocr models seeded into", store)
PY

# Pre-download the MinerU "basic" tier models (ONNX, ~0.8 GB) so PDF
# conversion with MinerU works offline at runtime. Same rationale as the
# EasyOCR store above: the download happens once per build layer and the
# runtime image only receives finished files. The runtime sets MINERU_HOME
# to this directory so the parser finds the weights instead of downloading
# them. To slim the image, delete this block and the matching COPY/ENV in
# the production stage — the MinerU option then needs one-time model
# download on the server (e.g. `mineru-kit models download --tier basic`).
ENV MINERU_HOME=/opt/mineru-home
RUN mineru-kit models download --tier basic

# X11/GL system libraries required by OpenCV (`import cv2`). The docling model
# prefetch below imports rapidocr -> cv2 during model validation, and the
# runtime needs the same when Docling uses the rapidocr OCR engine. The
# python:slim base image ships none of these; without them the import fails
# with "libxcb.so.1: cannot open shared object file". libgl1/libglib2.0-0 are
# also listed in the production stage's apt install.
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

# Pre-download the Docling models (layout + TableFormer + OCR, ~0.5 GB) so
# PDF conversion with Docling works offline at runtime. Same rationale as
# the MinerU store above: the download happens once per build layer and the
# runtime image only receives finished files. The runtime sets
# DOCLING_CACHE_DIR to this directory so the default Docling pipeline
# (layout + TableFormer V1 table structure + OCR) finds the weights instead
# of downloading them on first use. tableformerv2 is pre-seeded too so the
# opt-in 'docling_v2' method row also works offline. To slim the image,
# delete this block and the matching COPY/ENV in the production stage — the
# Docling option then needs a one-time model download on the server
# (`docling-tools models download layout tableformer tableformerv2 rapidocr
# easyocr`).
ENV DOCLING_CACHE_DIR=/opt/docling-cache
RUN docling-tools models download layout tableformer tableformerv2 rapidocr easyocr \
    -o /opt/docling-cache/models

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

# Copy the pre-downloaded EasyOCR model store seeded in the builder stage.
# settings.DEID_EASYOCR_MODEL_STORE defaults to this path (see
# chavi_client/settings.py), so the pixel-scrubbing OCR never attempts a
# runtime download; override the env var to seed models elsewhere.
COPY --from=builder --chown=appuser:appuser /opt/easyocr-model /opt/easyocr-model

# MinerU model store seeded in the builder stage; MINERU_HOME points here so
# the "basic" tier PDF conversion never attempts a runtime model download.
# Only 'basic' is pre-seeded: the opt-in 'mineru_standard' row's bundle
# (VLM included, several GB) downloads on first use where MINERU_HOME is
# writable — pre-seed it by adding `mineru-kit models download --tier
# standard` to the builder stage if standard-tier conversion is a regular
# part of your workflow.
COPY --from=builder --chown=appuser:appuser /opt/mineru-home /opt/mineru-home
ENV MINERU_HOME=/opt/mineru-home
# MinerU's small-model backend: 'onnx' (default) runs the basic tier on CPU,
# which works in every container. Set to 'torch' on GPU-reserved workers to
# use CUDA (the torch build in requirements.txt must match the GPU arch).
ENV MINERU_MODEL_SMALL_BACKEND=onnx

# Docling model store seeded in the builder stage; DOCLING_CACHE_DIR points
# here so Docling PDF conversion never attempts a runtime model download.
COPY --from=builder --chown=appuser:appuser /opt/docling-cache /opt/docling-cache
ENV DOCLING_CACHE_DIR=/opt/docling-cache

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
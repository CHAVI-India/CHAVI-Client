#!/bin/bash
set -e  # Exit on error

echo "========================================="
echo "Starting Django Application Entrypoint"
echo "========================================="

# Wait for database to be ready
echo "[1/6] Waiting for database connection..."
MAX_RETRIES=30
RETRY_COUNT=0

until python manage.py check --database default > /dev/null 2>&1; do
  RETRY_COUNT=$((RETRY_COUNT + 1))
  if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
    echo "ERROR: Database connection failed after $MAX_RETRIES attempts"
    exit 1
  fi
  echo "Database unavailable - waiting... (attempt $RETRY_COUNT/$MAX_RETRIES)"
  sleep 2
done
echo "✓ Database is ready!"

# Run migrations
echo "[2/6] Running database migrations..."
if ! python manage.py migrate --noinput 2>&1; then
    echo "========================================="
    echo "⚠ WARNING: Migration failed!"
    echo "========================================="
    echo ""
    echo "Running diagnostic script..."
    echo ""
    
    # Run diagnostic script
    bash /app/scripts/diagnose-migrations.sh
    
    echo ""
    echo "========================================="
    echo "CONTAINER STAYING ALIVE FOR MANUAL REPAIR"
    echo "========================================="
    echo ""
    echo "The container will stay running so you can fix the issue."
    echo ""
    echo "To connect to the container:"
    echo "  docker exec -it chaviclient-django bash"
    echo ""
    echo "Then run the repair script:"
    echo "  bash /app/scripts/repair-migrations.sh"
    echo ""
    echo "Or fix manually using the diagnostic output above."
    echo ""
    echo "========================================="
    
    # Keep container alive for manual intervention
    tail -f /dev/null
fi
echo "✓ Migrations completed successfully!"

# Model weights are NOT downloaded here by default: the web tier never
# runs models, and each Celery worker prepares its own scoped subset at
# startup (CHAVI_MODEL_SCOPE, see chavi_client/celery.py) — on-demand,
# only what that queue uses. Set CHAVI_PREFETCH_ON_BOOT=1 in .env to
# pre-warm the FULL shared store at deploy instead (avoids the workers
# doing it; useful before the first patient document of a fresh
# install). HF_TOKEN (optional, in .env) is used for HuggingFace
# downloads when set; blank = anonymous.
if [ -n "$CHAVI_PREFETCH_ON_BOOT" ]; then
    echo "[3/6] Pre-warming model store (CHAVI_PREFETCH_ON_BOOT set)..."
    python manage.py prefetch_models || echo "⚠ model store pre-warm had failures — see output above"
    echo "✓ Model store pre-warm complete!"
else
    echo "[3/6] Model store: skipping pre-warm (workers prepare their own scoped models at startup)"
fi

# Collect static files
echo "[4/6] Collecting static files..."
python manage.py collectstatic --noinput
echo "✓ Static files collected!"

# Create superuser if it doesn't exist
echo "[5/6] Setting up superuser..."
if python manage.py createsuperuser --noinput --username "$DJANGO_SUPERUSER_USERNAME" --email "$DJANGO_SUPERUSER_EMAIL" 2>/dev/null; then
    echo "✓ Superuser created: $DJANGO_SUPERUSER_USERNAME"
else
    echo "✓ Superuser already exists"
fi

# Start the server using the config file
echo "[6/6] Starting Gunicorn server..."
echo "========================================="
exec python -m gunicorn -c gunicorn.conf.py chavi_client.wsgi:application

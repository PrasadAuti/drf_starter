#!/bin/sh
set -e

# Wait for DB to be ready
echo "⏳ Waiting for database..."
until python - <<'EOF'
import psycopg2, os
try:
    psycopg2.connect(
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT", 5432)
    )
except Exception:
    exit(1)
EOF
do
  echo "Database unavailable, retrying in 2s..."
  sleep 2
done
echo "✅ Database is ready!"

echo "Applying database migrations..."
python manage.py migrate --noinput

# Collect static only in production
if [ "$DJANGO_SETTINGS_MODULE" = "config.settings.production" ]; then
  echo "Collecting static files..."
  python manage.py collectstatic --noinput
fi

echo "Starting server..."
exec "$@"

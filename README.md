# DRF Starter project

Django REST API backend with Celery task queue and Redis caching.

## 🚀 Prerequisites

- Docker and Docker Compose installed
- `.env` file configured (copy from `env.example`)

## 📋 Setup

1. **Copy environment file:**
   ```bash
   cp env.example .env
   ```

2. **Update `.env` file** with your configuration:
   - Database credentials
   - Secret key
   - Allowed hosts
   - Other environment-specific settings

## 🏃 Running the Project

### Local Development

Start all services (backend, postgres, redis, celery, celery_beat, flower):
```bash
docker compose -f local.yml up
```

Start in detached mode (background):
```bash
docker compose -f local.yml up -d
```

Build and start (rebuild images):
```bash
docker compose -f local.yml up --build
```

Stop all services:
```bash
docker compose -f local.yml down
```

Stop and remove volumes (⚠️ deletes database data):
```bash
docker compose -f local.yml down -v
```

View logs:
```bash
docker compose -f local.yml logs -f
```

View logs for specific service:
```bash
# Using service name
docker compose -f local.yml logs -f backend
docker compose -f local.yml logs -f postgres
docker compose -f local.yml logs -f redis
docker compose -f local.yml logs -f celery
docker compose -f local.yml logs -f celery_beat
docker compose -f local.yml logs -f flower
```

Execute commands in running container:
```bash
# Use SERVICE NAME (backend), not container name (be_app_local)
docker compose -f local.yml exec backend python manage.py migrate
docker compose -f local.yml exec backend python manage.py createsuperuser

# Alternative: Using container name directly with docker exec
docker exec be_app_local python manage.py migrate
docker exec be_app_local python manage.py createsuperuser
```

**Note:** With `docker compose exec`, use the **service name** (`backend`, `postgres`, `redis`, etc.), not the container name. Container names differ between environments:
- Local: `be_app_local`, `be_postgres_local`, `be_redis_local`, etc.
- Production: `be_app`, `be_postgres`, `be_redis`, etc.

### Production

Start all services:
```bash
docker compose -f prod.yml up -d
```

Build and start:
```bash
docker compose -f prod.yml up --build -d
```

Stop all services:
```bash
docker compose -f prod.yml down
```

Stop and remove volumes:
```bash
docker compose -f prod.yml down -v
```

View logs:
```bash
# All services
docker compose -f prod.yml logs -f

# Specific service
docker compose -f prod.yml logs -f backend
docker compose -f prod.yml logs -f celery
```

Restart a specific service:
```bash
# Using service name
docker compose -f prod.yml restart backend
docker compose -f prod.yml restart celery
docker compose -f prod.yml restart celery_beat
```

## 📦 Services

Service names (use these with `docker compose exec`):
- **backend**: Django application (port 8000)
  - Container: `be_app_local` (local) / `be_app` (prod)
- **postgres**: PostgreSQL database (port 5433 local, internal only in prod)
  - Container: `be_postgres_local` (local) / `be_postgres` (prod)
- **redis**: Redis cache and Celery broker (port 6380 local, internal only in prod)
  - Container: `be_redis_local` (local) / `be_redis` (prod)
- **celery**: Celery worker for async tasks
  - Container: `be_celery_local` (local) / `be_celery` (prod)
- **celery_beat**: Celery beat scheduler for periodic tasks
  - Container: `be_celery_beat_local` (local) / `be_celery_beat` (prod)
- **flower**: Celery monitoring dashboard (port 5555 local, 5556 prod)
  - Container: `be_flower_local` (local) / `be_flower` (prod)

## 🔧 Common Commands

> **Important:** Use **service names** (`backend`, `postgres`, `redis`, `celery`, `celery_beat`, `flower`) with `docker compose exec`, not container names.

### Database Migrations
```bash
# Local (using service name)
docker compose -f local.yml exec backend python manage.py migrate

# Production (using service name)
docker compose -f prod.yml exec backend python manage.py migrate

# Alternative using container name (local)
docker exec be_app_local python manage.py migrate

# Alternative using container name (production)
docker exec be_app python manage.py migrate
```

### Create Superuser
```bash
# Local (using service name)
docker compose -f local.yml exec backend python manage.py createsuperuser

# Production (using service name)
docker compose -f prod.yml exec backend python manage.py createsuperuser

# Alternative using container name (local)
docker exec -it be_app_local python manage.py createsuperuser

# Alternative using container name (production)
docker exec -it be_app python manage.py createsuperuser
```

### Shell Access
```bash
# Local (using service name)
docker compose -f local.yml exec backend python manage.py shell

# Production (using service name)
docker compose -f prod.yml exec backend python manage.py shell

# Alternative using container name (local)
docker exec -it be_app_local python manage.py shell

# Alternative using container name (production)
docker exec -it be_app python manage.py shell
```

### Collect Static Files (Production)
```bash
# Using service name
docker compose -f prod.yml exec backend python manage.py collectstatic --noinput

# Alternative using container name
docker exec be_app python manage.py collectstatic --noinput
```

### View Service Status
```bash
# Check running containers
docker ps

# Check status of all services (local)
docker compose -f local.yml ps

# Check status of all services (production)
docker compose -f prod.yml ps
```

## 🌐 Access Points

### Local Development
- API: http://localhost:8000
- Flower Dashboard: http://localhost:5555
- PostgreSQL: localhost:5433

### Production
- API: http://localhost:8000 (or your configured domain)
- Flower Dashboard: http://localhost:5556 (or your configured domain)

## 📝 Notes

- The entrypoint script automatically runs migrations and collects static files
- Local development uses volume mounts for hot reload
- Production uses optimized settings with health checks
- All services restart automatically in production mode

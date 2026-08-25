# MiniShop — full learning project

Stack:
- FastAPI
- SQLAlchemy 2 async
- PostgreSQL
- Redis
- Alembic
- Nginx load balancer / API gateway
- 3 FastAPI instances
- Docker Compose
- JWT authentication
- service + repository layers
- Redis rate limiting

## Start

```bash
cp .env.example .env
docker compose up --build
```

API gateway:
- http://localhost/docs
- http://localhost/health/live
- http://localhost/health/ready

The gateway is Nginx. It load-balances traffic between api1/api2/api3.

## Database migrations

Migrations are intentionally separate from API startup:

```bash
docker compose run --rm migrate
```

For a production deployment, run the migration job once before/alongside a compatible application rollout.

## Architecture

Client
  -> Nginx
      -> FastAPI api1
      -> FastAPI api2
      -> FastAPI api3
          -> PostgreSQL
          -> Redis

FastAPI instances are stateless. Request-scoped SQLAlchemy sessions are created by dependency injection. Business transactions are owned by service/use-case functions rather than by the entire HTTP request.

## Routes

Auth:
POST /auth/register
POST /auth/login
POST /auth/refresh

Users:
GET /users/me
PATCH /users/me
GET /users/{id}
DELETE /users/{id}

Products:
POST /products
GET /products
GET /products/{id}
PATCH /products/{id}
DELETE /products/{id}

Cart:
GET /cart
POST /cart/items
PATCH /cart/items/{product_id}
DELETE /cart/items/{product_id}
DELETE /cart

Orders:
POST /orders
GET /orders
GET /orders/{id}
POST /orders/{id}/cancel

Health:
GET /health/live
GET /health/ready

Rate limiting:
POST /auth/login is protected by Redis.

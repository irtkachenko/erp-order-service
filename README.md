# Order Service

Модуль обліку замовлень. Python / FastAPI / PostgreSQL + Next.js / React / Tailwind.

## 🚀 Запуск (Docker Compose)

```bash
docker compose up -d
```

| Сервіс    | URL                           |
|-----------|-------------------------------|
| Frontend  | http://localhost:3000         |
| API       | http://localhost:8000         |
| Swagger   | http://localhost:8000/docs    |
| Adminer   | http://localhost:8080         |
| PostgreSQL| localhost:5432                |

Код бекенду і фронтенду монтується з хости — зміни підхоплюються автоматично (hot-reload).
У dev-оточенні також доступний Adminer (http://localhost:8080) — веб-інтерфейс для перегляду PostgreSQL.

## 📁 Структура

```
├── back-end/             # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── api/          # Роутери (GET/POST/PATCH/DELETE)
│   │   ├── services/     # Бізнес-логіка + валідація
│   │   ├── repositories/ # SQLAlchemy CRUD
│   │   ├── schemas/      # Pydantic моделі (request/response)
│   │   └── exceptions/   # Кастомні HTTP-ексепшени
│   ├── docs/             # Документація
│   ├── Dockerfile
│   └── requirements.txt
├── front-end/            # Next.js 14 + Tailwind
│   ├── src/
│   │   ├── app/          # Сторінки (App Router)
│   │   ├── components/   # Sidebar, OrderForm
│   │   └── lib/          # API клієнт
│   └── Dockerfile
├── docker-compose.yml       # dev (hot-reload + Adminer)
├── docker-compose.prod.yml  # production
└── .gitignore
```

## 🏛 Архітектура бекенду

```
API (app/api/) → Services (app/services/) → Repositories (app/repositories/) → PostgreSQL
```

- **Routers** — тільки маршрутизація HTTP
- **Services** — бізнес-логіка, валідація, HTTPException
- **Repositories** — чисті SQLAlchemy запити

## 🧪 API Endpoints

| Метод   | Шлях                          | Опис                        |
|---------|-------------------------------|-----------------------------|
| GET     | `/clients/`                   | Список клієнтів             |
| POST    | `/clients/`                   | Створити клієнта            |
| PATCH   | `/clients/{id}`               | Оновити клієнта             |
| DELETE  | `/clients/{id}`               | Видалити клієнта            |
| GET     | `/clients/{id}/orders`        | Замовлення клієнта          |
| GET     | `/products/`                  | Список товарів              |
| POST    | `/products/`                  | Створити товар              |
| PATCH   | `/products/{id}`              | Оновити товар               |
| DELETE  | `/products/{id}`              | Видалити товар              |
| GET     | `/orders/`                    | Список замовлень            |
| POST    | `/orders/`                    | Створити замовлення         |
| DELETE  | `/orders/{id}`                | Видалити замовлення         |
| GET     | `/health`                     | Health check                |

## 🧪 Тестування (pytest)

```bash
cd back-end && pytest -v
```

Тести лежать у `back-end/tests/`:

| Файл              | Що тестує                        |
|-------------------|----------------------------------|
| `test_clients.py` | CRUD клієнтів                    |
| `test_orders.py`  | Створення, список, фільтрація    |
| `test_products.py`| CRUD товарів                     |

Використовується `pytest` + `httpx.AsyncClient` для інтеграційних тестів через FastAPI TestClient.
Конфігурація в `pytest.ini` — `testpaths = tests`, `pythonpath = .`.
Фікстури (БД, клієнт) винесені в `conftest.py`.

## 🗄 Міграції (Alembic)

```bash
cd back-end && alembic upgrade head    # застосувати міграції
cd back-end && alembic revision --autogenerate -m "опис"  # створити нову
```

Міграції генеруються автоматично з SQLAlchemy моделей (`app/models.py`).
Конфіг: `alembic.ini` + `alembic/` (скрипти міграцій).

У development режимі (`docker compose up -d`) міграції запускаються вручну або через `alembic upgrade head`.
У production (`docker-compose.prod.yml`) — виконуються автоматично перед стартом API.
Детальніше — `back-end/docs/MIGRATIONS.md`.

## 🏭 Production (Docker)

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Production stack будує бекенд з `production` target, виконує `alembic upgrade head`,
будує фронтенд з standalone output, додає healthchecks, non-root користувачів та restart policies.

| Змінна                   | За замовчуванням      | Опис                        |
|--------------------------|------------------------|-----------------------------|
| `FRONTEND_EXTERNAL_PORT` | `3000`                 | Порт фронтенду              |
| `BACKEND_EXTERNAL_PORT`  | `8000`                 | Порт API                    |
| `NEXT_PUBLIC_API_URL`    | (обов'язкова)          | URL API для Next.js (build) |

## 🎨 Фронтенд

Next.js 14 (App Router) + Tailwind CSS, темна тема, Linear-стиль.

```
src/
├── app/               # Сторінки (App Router)
│   ├── layout.tsx     # Кореневий layout з Sidebar
│   ├── page.tsx       # Dashboard / Orders
│   ├── clients/       # Сторінка клієнтів
│   └── products/      # Сторінка товарів
├── components/        # UI компоненти
│   ├── sidebar.tsx    # Навігація (Orders, Clients, Products)
│   └── order-form.tsx # Модальне вікно створення замовлення
├── api/               # Типізовані функції для запитів до API
│   ├── client.ts      # Client CRUD
│   ├── order.ts       # Order CRUD
│   └── product.ts     # Product CRUD
└── lib/
    └── api.ts         # Базовий HTTP-клієнт (fetch + обробка помилок)
```

Ключові рішення:
- **`lib/api.ts`** — єдина точка входу для HTTP-запитів: додає `Content-Type`, парсить помилки (включно з Pydantic `detail`), коректно обробляє `204 No Content`.
- **API модулі** (`api/`) — кожен ресурс має свій файл з TypeScript типами (`Client`, `Order`, `Product`) і функціями (`getClients`, `createOrder` тощо).
- **Dashboard** (`page.tsx`) — статистика (Revenue, Orders, Clients), фільтр за клієнтом, таблиця замовлень з видаленням.
- **OrderForm** — модалка з вибором клієнта та списком товарів (динамічне додавання рядків).
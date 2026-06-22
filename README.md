# Order Service

Модуль обліку замовлень. Python / FastAPI / PostgreSQL + Next.js 14 / React / Tailwind CSS.

## 🚀 Запуск проекту в Docker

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

### Інші корисні команди

| Команда | Опис |
|---------|------|
| `docker compose down` | Зупинити проект |
| `docker compose logs -f` | Логи всіх сервісів |
| `docker compose up -d --build` | Перебудувати та запустити |
| `docker compose build --no-cache backend` | Перебудувати бекенд без кешу |

## 📁 Структура

```
├── back-end/                 # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── api/              # Роутери (GET/POST/PATCH/DELETE)
│   │   │   ├── routers/      # clients, products, orders
│   │   │   └── exception_handlers.py
│   │   ├── services/         # Бізнес-логіка + валідація
│   │   ├── repositories/     # SQLAlchemy CRUD
│   │   ├── schemas/          # Pydantic моделі (request/response)
│   │   ├── exceptions/       # Кастомні HTTP-ексепшени (ієрархія)
│   │   ├── common/           # Спільні модулі
│   │   │   ├── pagination.py # Пагінація (skip/limit)
│   │   │   └── cache.py      # In-memory кеш (TTLCache)
│   │   ├── database.py       # Підключення до БД, get_db()
│   │   ├── models.py         # SQLAlchemy моделі
│   │   └── main.py           # Точка входу FastAPI
│   ├── docs/                 # Документація
│   │   └── MIGRATIONS.md
│   ├── tests/                # Інтеграційні тести (pytest)
│   ├── alembic/              # Міграції БД
│   ├── Dockerfile
│   └── requirements.txt
├── front-end/                # Next.js 14 + Tailwind CSS
│   ├── src/
│   │   ├── app/              # Сторінки (App Router)
│   │   │   ├── layout.tsx    # Кореневий layout з Sidebar
│   │   │   ├── page.tsx      # Dashboard / Orders
│   │   │   ├── clients/      # Сторінка клієнтів
│   │   │   └── products/     # Сторінка товарів
│   │   ├── components/       # UI компоненти
│   │   │   ├── sidebar.tsx   # Навігація (Orders, Clients, Products)
│   │   │   └── order-form.tsx# Модальне вікно створення замовлення
│   │   ├── api/              # Типізовані функції для запитів до API
│   │   │   ├── client.ts     # Client CRUD
│   │   │   ├── order.ts      # Order CRUD
│   │   │   └── product.ts    # Product CRUD
│   │   └── lib/
│   │       └── api.ts        # Базовий HTTP-клієнт (fetch + обробка помилок)
│   └── Dockerfile
├── docker-compose.yml        # dev (hot-reload + Adminer)
├── docker-compose.prod.yml   # production
└── .gitignore
```

## 🏛 Архітектура бекенду

```
API (app/api/routers/) → Services (app/services/) → Repositories (app/repositories/) → PostgreSQL
```

- **Routers** — тільки маршрутизація HTTP, залежності (пагінація, БД)
- **Services** — бізнес-логіка, валідація, виклик репозиторіїв, підіймання винятків
- **Repositories** — чисті SQLAlchemy запити, обробка `IntegrityError` → кастомні винятки

### Додаткові шари

- **Schemas** — Pydantic моделі для валідації запитів (`*Create`, `*Update`) та серіалізації відповідей (`*Response`)
- **Exceptions** — ієрархія кастомних винятків (`AppError` → `NotFoundError`, `ConflictError`, `BadRequestError`), які автоматично перетворюються на JSON-відповіді через глобальний `exception_handler`
- **Common** — спільні модулі: пагінація (`get_pagination`), in-memory кеш (`TTLCache` для списків клієнтів і товарів з TTL 60 с)
- **Database** — `get_db()` залежність з автоматичним commit/rollback, `wait_for_db()` для очікування БД при старті

### Rate Limiting

На API налаштовано обмеження запитів через `slowapi` — 60 запитів на хвилину з IP-адреси (з урахуванням `X-Forwarded-For` / `X-Real-IP`).

### CORS

Налаштовано CORS для фронтенд-URL (змінна `FRONTEND_URL`, за замовчуванням `http://localhost:3000`).

## 🧪 API Endpoints

| Метод   | Шлях                          | Опис                        |
|---------|-------------------------------|-----------------------------|
| GET     | `/clients/`                   | Список клієнтів             |
| GET     | `/clients/{id}`               | Отримати клієнта за ID      |
| POST    | `/clients/`                   | Створити клієнта            |
| PATCH   | `/clients/{id}`               | Оновити клієнта             |
| DELETE  | `/clients/{id}`               | Видалити клієнта            |
| GET     | `/clients/{id}/orders`        | Замовлення клієнта          |
| GET     | `/products/`                  | Список товарів              |
| GET     | `/products/{id}`              | Отримати товар за ID        |
| POST    | `/products/`                  | Створити товар              |
| PATCH   | `/products/{id}`              | Оновити товар               |
| DELETE  | `/products/{id}`              | Видалити товар              |
| GET     | `/orders/`                    | Список замовлень            |
| POST    | `/orders/`                    | Створити замовлення         |
| PATCH   | `/orders/{id}`                | Оновити замовлення          |
| DELETE  | `/orders/{id}`                | Видалити замовлення         |
| GET     | `/health`                     | Health check                |

### Пагінація

Усі endpoints зі списками підтримують пагінацію через query-параметри:
- `skip` — кількість записів для пропуску (за замовчуванням 0)
- `limit` — максимум записів на сторінку (1–200, за замовчуванням 50)

### Фільтрація

- `GET /orders/?client_id={id}` — фільтрація замовлень за клієнтом

## 🗄 Моделі даних

### Client
| Поле   | Тип         | Обмеження                     |
|--------|-------------|-------------------------------|
| id     | Integer     | PK, autoincrement             |
| name   | String(255) | NOT NULL                      |
| email  | String(255) | UNIQUE, NOT NULL              |
| phone  | String(50)  | UNIQUE, nullable              |

### Product
| Поле        | Тип           | Обмеження                     |
|-------------|---------------|-------------------------------|
| id          | Integer       | PK, autoincrement             |
| sku         | String(50)    | UNIQUE, NOT NULL, indexed     |
| name        | String(255)   | NOT NULL                      |
| description | String(500)   | nullable                      |
| price       | Numeric(10,2) | NOT NULL                      |

### Order
| Поле        | Тип           | Обмеження                     |
|-------------|---------------|-------------------------------|
| id          | Integer       | PK, autoincrement             |
| client_id   | Integer       | FK → clients.id (CASCADE)     |
| total_price | Numeric(10,2) | NOT NULL, default 0           |

### OrderItem
| Поле       | Тип           | Обмеження                     |
|------------|---------------|-------------------------------|
| id         | Integer       | PK, autoincrement             |
| order_id   | Integer       | FK → orders.id (CASCADE)      |
| product_id | Integer       | FK → products.id (RESTRICT)   |
| quantity   | Integer       | NOT NULL, default 1           |
| unit_price | Numeric(10,2) | NOT NULL (ціна на момент створення) |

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

Тести використовують SQLite in-memory замість PostgreSQL (змінна `DATABASE_URL=sqlite:///./test.db`).

## 🗄 Міграції (Alembic)

```bash
cd back-end && alembic upgrade head              # застосувати міграції
cd back-end && alembic revision --autogenerate -m "опис"  # створити нову
```

Міграції генеруються автоматично з SQLAlchemy моделей (`app/models.py`).
Конфіг: `alembic.ini` + `alembic/` (скрипти міграцій).

У development режимі (`docker compose up -d`) міграції запускаються автоматично при старті бекенду.
У production (`docker-compose.prod.yml`) — виконуються автоматично перед стартом API.
Детальніше — `back-end/docs/MIGRATIONS.md`.

## 🏭 Production (Docker)

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Production stack будує бекенд з `production` target, виконує `alembic upgrade head`,
будує фронтенд з standalone output, додає healthchecks, non-root користувачів та restart policies.

### Змінні середовища

| Змінна                   | За замовчуванням      | Опис                        |
|--------------------------|------------------------|-----------------------------|
| `FRONTEND_EXTERNAL_PORT` | `3000`                 | Порт фронтенду              |
| `BACKEND_EXTERNAL_PORT`  | `8000`                 | Порт API                    |
| `NEXT_PUBLIC_API_URL`    | (обов'язкова)          | URL API для Next.js (build) |
| `FRONTEND_URL`           | `http://localhost:3000` | URL фронтенду для CORS      |
| `DATABASE_URL`           | (обов'язкова)          | URL підключення до БД       |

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

### Ключові рішення

- **`lib/api.ts`** — єдина точка входу для HTTP-запитів: додає `Content-Type`, парсить помилки (включно з Pydantic `detail`), коректно обробляє `204 No Content`
- **API модулі** (`api/`) — кожен ресурс має свій файл з TypeScript типами (`Client`, `Order`, `Product`) і функціями (`getClients`, `createOrder` тощо)
- **Dashboard** (`page.tsx`) — статистика (Revenue, Orders, Clients), фільтр за клієнтом, таблиця замовлень з видаленням
- **OrderForm** — модалка з вибором клієнта та списком товарів (динамічне додавання рядків з +/-)
- **Clients page** — таблиця клієнтів з редагуванням/видаленням, розгортання замовлень по клієнту (inline expand)
- **Products page** — таблиця товарів з редагуванням/видаленням
- **Sidebar** — навігація з підсвічуванням активної сторінки (clsx)
- **big.js** — використовується для точних фінансових розрахунків (уникнення проблем з плаваючою комою)
- **lucide-react** — іконки
- **AbortController** — скасування запитів при розмонтуванні компонента (запобігання race conditions)

### Сторінки

1. **Dashboard** (`/`) — головна сторінка зі статистикою та таблицею замовлень
2. **Clients** (`/clients`) — управління клієнтами (CRUD + перегляд замовлень)
3. **Products** (`/products`) — управління товарами (CRUD)

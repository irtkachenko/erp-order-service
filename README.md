# Light ERP — Order Service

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
| PostgreSQL| localhost:5432                |

Код бекенду і фронтенду монтується з хости — зміни підхоплюються автоматично (hot-reload).

## 📁 Структура

```
├── back-end/             # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── api/          # Роутери (GET/POST)
│   │   ├── services/     # Бізнес-логіка
│   │   └── repositories/ # CRUD (БД)
│   ├── docs/             # Документація
│   ├── Dockerfile
│   └── requirements.txt
├── front-end/            # Next.js 14 + Tailwind
│   ├── src/
│   │   ├── app/          # Сторінки (App Router)
│   │   ├── components/   # Sidebar, OrderForm
│   │   └── lib/          # API клієнт
│   └── Dockerfile
├── docker-compose.yml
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

| Метод | Шлях                           | Опис                    |
|-------|--------------------------------|-------------------------|
| GET   | `/clients/`                    | Список клієнтів         |
| POST  | `/clients/`                    | Створити клієнта        |
| GET   | `/products/`                   | Список товарів          |
| POST  | `/products/`                   | Створити товар          |
| GET   | `/orders/`                     | Список замовлень        |
| POST  | `/orders/`                     | Створити замовлення     |
| GET   | `/orders/{client_id}/orders/`  | Замовлення клієнта      |
| GET   | `/health`                      | Health check            |

## 🎨 Фронтенд (Linear-стиль)

Темна тема, тонкі бордери (`border-zinc-800`), Inter font, мікроанімації.
Компоненти:
- **Sidebar** — навігація (Orders, Clients, Products)
- **Dashboard** — статистика + таблиця замовлень
- **OrderForm** — модальне вікно створення замовлення з вибором клієнта/товарів
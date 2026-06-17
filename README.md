# Light ERP — Order Service

Модуль обліку замовлень. Python / FastAPI / PostgreSQL.

## 📁 Структура

```
├── back-end/         # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── api/           # Роутери
│   │   ├── services/      # Бізнес-логіка
│   │   └── repositories/  # CRUD
│   ├── Dockerfile
│   └── requirements.txt
├── front-end/        # React (в розробці)
├── docker-compose.yml
└── .gitignore
```

## 🚀 Запуск (Docker Compose)

```bash
docker compose up -d
```

PostgreSQL піднімається в тому ж compose-стеку, `DATABASE_URL` передається автоматично.
Зміни коду миттєво підхоплюються через hot-reload.

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`

## 🚀 Запуск без Docker

```bash
cd back-end
python -m venv venv && venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env                           # налаштувати DATABASE_URL
uvicorn app.main:app --reload --port 8000
```

## 📦 Продакшн

```bash
docker build -t erp-order-service -f back-end/Dockerfile --target production back-end/
docker run -p 8000:8000 -e DATABASE_URL=postgresql://user:pass@host:5432/db erp-order-service
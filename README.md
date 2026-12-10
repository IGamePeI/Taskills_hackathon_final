## Стек

- **Python 3.12 + FastAPI**
- **PostgreSQL + PgBouncer**
- **Redis**
- **S3**
- **Мониторинг:** Prometheus + Grafana + Loki + Promtail
- **Пакетный менеджер:** uv

## Как запустить

Из корневой папки проекта:

```bash
docker compose up --build -d
```

После запуска будут доступны:
- **Swagger UI (документация API):** `http://localhost:8090/docs`
- **Grafana (дашборды и логи):** `http://localhost:3000`

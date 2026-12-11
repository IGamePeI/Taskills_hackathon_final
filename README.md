## Frontend
- Каталог и просмотр: витрина с популярными гайдами, фильтрация, предпросмотр и пошаговый плеер инструкций.
- Личный кабинет: регистрация, авторизация, управление профилем, отслеживание прогресса прохождения и список своих инструкций.

## Стек

- Backend: Python 3.12, FastAPI, uv, JWT, slowAPI, SQLAlchemy
- Frontend: Vue 3, TypeScript,  Vite, Pinia, SCSS, раздача через Nginx
- Базы данных и кэш: PostgreSQL, PgBouncer, Redis, S3
- Мониторинг: Prometheus, Grafana, Loki, Promtail
- Вспомогателные: docker, docker-compose

## Как запустить

Из корневой папки проекта:

```bash
docker compose up --build
```

После запуска будут доступны:
- Frontend: `http://localhost`
- Swagger UI (документация API): `http://localhost:8090/docs`
- Grafana (дашборды и логи): `http://localhost:3000`
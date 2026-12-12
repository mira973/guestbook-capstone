## [1.3.0] — 2026-12-12

### Added
- Liveness и Readiness endpoints.
- Проверка доступности PostgreSQL.
- Структурированное JSON-логирование через structlog.
- HTTP middleware для сбора метрик.
- Counter и Histogram через prometheus-client.
- Prometheus для мониторинга приложения.
- Grafana с RED-дашбордом.
- Автоматическое подключение источника данных Grafana через provisioning.
- Alertmanager с правилами ServiceDown и HighErrorRate.
- Webhook для получения уведомлений.
- Нагрузочное тестирование с помощью k6.

### Changed
- Docker Compose расширен до пяти сервисов.
- Обновлены зависимости проекта.
- Изменён формат ответа `/health`.
- Обновлены тесты приложения.
- Обновлена конфигурация переменных окружения.
- Полностью переработан README.

### Security
- Пароли PostgreSQL и Grafana вынесены в переменные окружения.
- Конфиденциальные данные исключены из структурированных логов приложения.

### Infrastructure
- FastAPI + PostgreSQL.
- Prometheus + Grafana + Alertmanager.
- Автоматические проверки Ruff и pytest.
- Публикация Docker-образов в GHCR через GitHub Actions.


## [1.2.0] - 2026-11-04

### Added
- В ответ GET / добавлено поле service.

### Changed
- Версия приложения обновлена до v1.2.0.


# Changelog

## [1.1.0] - 2026-10-28

### Changed
- В ответ GET / добавлено поле version.
- Версия приложения обновлена до v1.1.0.



## [1.0.0] - 2026-10-27

### Added
- API гостевой книги на FastAPI.
- Эндпоинты GET /, GET /health, GET /messages.
- Эндпоинт POST /messages.
- Хранение сообщений в PostgreSQL.
- Dockerfile и Docker Compose.
- Управление зависимостями через uv.
- Автоматические проверки Ruff и pytest.
- Публикация Docker-образа в GHCR.
# Guestbook — Observability

REST API гостевой книги на FastAPI и PostgreSQL с полноценной инфраструктурой мониторинга, структурированным логированием, алертингом и нагрузочным тестированием.

Проект является продолжением Guestbook Capstone первого модуля. К существующей инфраструктуре Docker и CI/CD добавлены инструменты наблюдаемости.

## Содержание

- [Технологический стек](#stack)
- [Архитектура проекта](#architecture)
- [Структура проекта](#structure)
- [Установка и запуск](#installation)
- [API](#api)
- [Healthchecks](#healthchecks)
- [Структурированные логи](#logging)
- [RED-метрики](#metrics)
- [Prometheus](#prometheus)
- [Grafana](#grafana)
- [Alertmanager](#alertmanager)
- [Нагрузочное тестирование](#k6)
- [Приёмочный тест](#acceptance)
- [CI/CD](#cicd)
- [Безопасность](#security)
- [Остановка проекта](#shutdown)

---

<a name="stack"></a>
## 1. Технологический стек

| Технология | Назначение |
|---|---|
| Python | Язык программирования |
| FastAPI | REST API |
| PostgreSQL | Хранение данных |
| Pydantic | Валидация данных и конфигурация |
| psycopg | Взаимодействие с PostgreSQL |
| structlog | Структурированное логирование |
| Prometheus Client | Инструментирование приложения |
| Prometheus | Сбор и хранение метрик |
| Grafana | Визуализация метрик |
| Alertmanager | Доставка уведомлений |
| k6 | Нагрузочное тестирование |
| Docker | Контейнеризация |
| Docker Compose | Управление сервисами |
| uv | Управление зависимостями |
| Ruff | Линтинг |
| Pytest | Тестирование |
| GitHub Actions | CI/CD |
| GHCR | Хранилище Docker-образов |

---

<a name="architecture"></a>
## 2. Архитектура проекта

```mermaid
flowchart TD
    User[HTTP Client / k6] --> App[FastAPI]
    App --> DB[(PostgreSQL)]
    Prometheus -->|Scrape /metrics| App
    Grafana -->|PromQL| Prometheus
    Prometheus -->|Alerts| Alertmanager
    Alertmanager -->|POST /alerts/webhook| App
    App --> Logs[Structured JSON Logs]
```

Инфраструктура состоит из пяти сервисов Docker Compose:

- app — приложение FastAPI.
- db — база данных PostgreSQL.
- prometheus — сбор и хранение метрик.
- grafana — визуализация данных.
- alertmanager — маршрутизация уведомлений.

Все сервисы взаимодействуют внутри сети Docker Compose.

---

<a name="structure"></a>
## 3. Структура проекта

```text
guestbook/
├── .github/
│   └── workflows/
│       └── ci.yml
├── grafana/
│   └── provisioning/
│       └── datasources/
│           └── datasource.yaml
├── .dockerignore
├── .env.example
├── .gitignore
├── .python-version
├── alert_rules.yml
├── alertmanager.yml
├── CHANGELOG.md
├── compose.yaml
├── config.py
├── Dockerfile
├── load-test.js
├── main.py
├── prometheus.yml
├── pyproject.toml
├── README.md
├── RUNBOOK.md
├── test_main.py
└── uv.lock
```

---

<a name="installation"></a>
## 4. Установка и запуск

### Требования

- Git
- Docker Desktop
- Docker Compose
- Python 3.12+
- uv
- k6

### Клонирование репозитория

```bash
git clone https://github.com/mira973/guestbook-capstone.git
cd guestbook-capstone
```

### Настройка окружения

Создайте локальный файл `.env` на основе шаблона:

```bash
cp .env.example .env
```

Заполните переменные окружения собственными значениями.

| Переменная | Назначение |
|---|---|
| GREETING | Приветственное сообщение |
| DATABASE_URL | Строка подключения к PostgreSQL |
| POSTGRES_PASSWORD | Пароль PostgreSQL |
| GRAFANA_PASSWORD | Пароль администратора Grafana |

Файл `.env` исключён из Git.

### Запуск инфраструктуры

```bash
docker compose up --build -d
```

Проверка состояния контейнеров:

```bash
docker compose ps
```

### Доступные сервисы

| Сервис | Адрес |
|---|---|
| FastAPI | [localhost:8000](http://localhost:8000) |
| Swagger UI | [localhost:8000/docs](http://localhost:8000/docs) |
| Healthcheck | [localhost:8000/health](http://localhost:8000/health) |
| Readiness | [localhost:8000/ready](http://localhost:8000/ready) |
| Metrics | [localhost:8000/metrics](http://localhost:8000/metrics) |
| Prometheus | [localhost:9090](http://localhost:9090) |
| Grafana | [localhost:3000](http://localhost:3000) |
| Alertmanager | [localhost:9093](http://localhost:9093) |

Для первого входа в Grafana используется логин `admin` и пароль из переменной `GRAFANA_PASSWORD`.

---

<a name="api"></a>
## 5. API

| Метод | Эндпоинт | Назначение |
|---|---|---|
| GET | / | Информация о сервисе |
| GET | /health | Проверка живости приложения |
| GET | /ready | Проверка готовности приложения |
| GET | /messages | Получение сообщений |
| POST | /messages | Добавление сообщения |
| GET | /metrics | Получение метрик |
| POST | /alerts/webhook | Получение уведомлений |

### Добавление сообщения

```bash
curl -X POST http://localhost:8000/messages \
  -H "Content-Type: application/json" \
  -d '{"author":"Alice","text":"Hello!"}'
```

### Получение сообщений

```bash
curl http://localhost:8000/messages
```

Интерактивная документация API доступна через Swagger UI.

---

<a name="healthchecks"></a>
## 6. Healthchecks

В приложении разделены два типа проверки состояния: Liveness и Readiness.

### Liveness

Эндпоинт `/health` проверяет работоспособность процесса приложения и не зависит от PostgreSQL.

```bash
curl -i http://localhost:8000/health
```

Ответ:

```json
{
    "status": "alive"
}
```

### Readiness

Эндпоинт `/ready` проверяет доступность PostgreSQL посредством выполнения SQL-запроса:

```sql
SELECT 1;
```

Для подключения к базе установлен таймаут `connect_timeout=2`.

При доступной базе возвращается HTTP 200:

```json
{
    "status": "ready"
}
```

При недоступной базе возвращается HTTP 503:

```json
{
    "detail": "not ready"
}
```

### Проверка при отказе базы данных

```bash
docker compose stop db

curl -i http://localhost:8000/health
curl -i http://localhost:8000/ready
```

| Эндпоинт | База доступна | База недоступна |
|---|---|---|
| /health | 200 | 200 |
| /ready | 200 | 503 |

Восстановление базы:

```bash
docker compose start db
```

Разделение Liveness и Readiness позволяет отличать отказ приложения от отказа его внешних зависимостей.

---

<a name="logging"></a>
## 7. Структурированные логи

Для логирования используется библиотека `structlog`.

HTTP-запросы логируются централизованно через middleware после получения ответа.

Пример структурированного лога:

```json
{
    "method": "GET",
    "path": "/ready",
    "status": 200,
    "event": "http_request",
    "level": "info",
    "timestamp": "2026-12-12T12:00:00Z"
}
```

При недоступной базе данных регистрируется событие:

```json
{
    "event": "readiness_failed",
    "reason": "database_unavailable",
    "level": "warning"
}
```

Просмотр логов:

```bash
docker compose logs app
```

Просмотр логов в реальном времени:

```bash
docker compose logs -f app
```

Пароли, токены и строки подключения к базе не записываются приложением в структурированные логи.

---

<a name="metrics"></a>
## 8. RED-метрики

Мониторинг приложения построен на методе RED.

| Метрика | Назначение |
|---|---|
| Rate | Количество запросов в секунду |
| Errors | Доля ошибочных запросов |
| Duration | Время обработки запросов |

Для сбора метрик используется библиотека `prometheus-client`.

В приложении объявлены две модульные метрики:

### Counter

```text
http_requests_total
```

Метки:

- method
- path
- status

Счётчик хранит количество обработанных HTTP-запросов.

### Histogram

```text
http_request_duration_seconds
```

Метки:

- method
- path

Гистограмма хранит распределение времени обработки запросов.

Измерение времени производится с помощью `time.perf_counter()`.

### Проверка метрик

```bash
curl -s http://localhost:8000/metrics
```

Проверка Counter:

```bash
curl -s http://localhost:8000/metrics | grep http_requests_total
```

Проверка Histogram:

```bash
curl -s http://localhost:8000/metrics | grep http_request_duration_seconds_bucket
```

---

<a name="prometheus"></a>
## 9. Prometheus

Prometheus используется для автоматического сбора и хранения метрик приложения.

Конфигурация находится в файле `prometheus.yml`.

```yaml
global:
  scrape_interval: 5s
```

Prometheus опрашивает приложение каждые пять секунд.

Цель мониторинга:

```text
http://app:8000/metrics
```

Проверить состояние цели можно в интерфейсе:

[Prometheus Targets](http://localhost:9090/targets)

Ожидаемое состояние:

```text
guestbook — UP
```

---

<a name="grafana"></a>
## 10. Grafana

Grafana используется для визуализации RED-метрик.

Источник данных Prometheus подключается автоматически через provisioning.

Конфигурация:

```text
grafana/provisioning/datasources/datasource.yaml
```

Адрес источника данных:

```text
http://prometheus:9090
```

### Guestbook RED Dashboard

Дашборд состоит из трёх панелей.

#### Rate

Количество запросов в секунду.

```promql
rate(http_requests_total[1m])
```

#### Errors

Процент запросов, завершившихся серверной ошибкой 5xx.

```promql
sum(rate(http_requests_total{status=~"5.."}[5m]))
/
sum(rate(http_requests_total[5m])) * 100
```

#### Duration (p95)

Приблизительный 95-й перцентиль времени обработки запросов.

```promql
histogram_quantile(
    0.95,
    sum(rate(http_request_duration_seconds_bucket[5m])) by (le)
)
```

Дашборд создан через интерфейс Grafana и сохраняется в Docker volume `grafana_data`.

При развёртывании на новом компьютере необходимо создать три панели вручную, используя указанные PromQL-запросы.

### Генерация трафика

```bash
for i in $(seq 1 30); do
    curl -s -o /dev/null http://localhost:8000/
done
```

Открыть Grafana:

[Grafana Dashboard](http://localhost:3000)

---

<a name="alertmanager"></a>
## 11. Alertmanager

Alertmanager получает уведомления от Prometheus, группирует их и отправляет на webhook приложения.

Правила алертинга находятся в файле:

```text
alert_rules.yml
```

Конфигурация доставки:

```text
alertmanager.yml
```

### Правила алертинга

| Правило | Условие | Продолжительность |
|---|---|---|
| ServiceDown | Приложение недоступно для Prometheus | 1 минута |
| HighErrorRate | Доля ошибок 5xx превышает 5% за последние 5 минут | 2 минуты |

### Состояния алертов

```mermaid
flowchart LR
    Inactive --> Pending
    Pending --> Firing
    Firing --> Resolved
    Resolved --> Inactive
```

- Inactive — условие не выполняется.
- Pending — условие выполняется, но ещё не выдержано заданное время.
- Firing — алерт сработал.
- Resolved — проблема устранена.

### Webhook

Alertmanager отправляет POST-запросы на эндпоинт:

```text
http://app:8000/alerts/webhook
```

Входящие данные валидируются с помощью Pydantic.

Пример события в логах:

```json
{
    "event": "alert_received",
    "alertname": "HighErrorRate",
    "severity": "critical",
    "status": "firing",
    "summary": "Высокая доля ошибок",
    "level": "warning"
}
```

Проверка алертов:

[Prometheus Alerts](http://localhost:9090/alerts)

Просмотр полученных уведомлений:

```bash
docker compose logs app | grep alert_received
```

---

<a name="k6"></a>
## 12. Нагрузочное тестирование

Для нагрузочного тестирования используется k6.

Сценарий расположен в файле:

```text
load-test.js
```

### Проверка установки

```bash
k6 version
```

### Обычное нагрузочное тестирование

Сценарий использует динамический профиль нагрузки:

| Этап | Продолжительность | Пользователи |
|---|---|---|
| Разгон | 5 секунд | До 10 VU |
| Плато | 5 секунд | 10 VU |
| Снижение | 3 секунды | До 0 VU |

Критерии успешности:

- p95 времени ответа меньше 500 мс.
- Доля неудачных запросов меньше 1%.

Запуск:

```bash
k6 run load-test.js
```

### Проверка алертинга под нагрузкой

Для проверки HighErrorRate необходимо временно изменить профиль нагрузки в `load-test.js`:

```javascript
export const options = {
    stages: [
        { duration: "10s", target: 10 },
        { duration: "5m", target: 10 },
        { duration: "10s", target: 0 },
    ],
    thresholds: {
        checks: ["rate>0.99"],
    },
};
```

В функции сценария изменить ожидаемый статус ответа на 503:

```javascript
check(res, {
    "status 503": (r) => r.status === 503,
});
```

Запросы направляются на `/ready`.

Перед тестом необходимо убедиться, что HighErrorRate находится в состоянии Inactive.

Остановить PostgreSQL:

```bash
docker compose stop db
```

Запустить нагрузку:

```bash
k6 run load-test.js
```

Наблюдать за состоянием алерта:

[Prometheus Alerts](http://localhost:9090/alerts)

Проверить получение уведомления:

```bash
docker compose logs -f app | grep --line-buffered alert_received
```

Ожидаемый результат:

- Запросы к `/ready` возвращают HTTP 503.
- На дашборде Grafana отображается нагрузка.
- HighErrorRate переходит в состояние Firing.
- Alertmanager отправляет уведомление.
- Приложение регистрирует событие `alert_received`.

После тестирования необходимо восстановить базу:

```bash
docker compose start db
```

Проверить готовность приложения:

```bash
curl -i http://localhost:8000/ready
```

Вернуть исходный сценарий обычного нагрузочного тестирования.

---

<a name="acceptance"></a>
## 13. Приёмочный тест

| Проверка | Ожидаемый результат |
|---|---|
| Docker Compose | Работают все пять сервисов |
| Liveness | HTTP 200 при отключённой БД |
| Readiness | HTTP 503 при отключённой БД |
| Восстановление БД | Readiness возвращает HTTP 200 |
| Логирование | Структурированные JSON-логи |
| Counter | Счётчик запросов обновляется |
| Histogram | Задержки записываются |
| Prometheus | Target UP |
| Grafana | Три панели RED |
| Alertmanager | Доставка уведомлений |
| k6 | Управляемая нагрузка вызывает алерт |
| Webhook | Событие alert_received в логах |

---

<a name="cicd"></a>
## 14. CI/CD

Проект использует GitHub Actions для автоматической проверки и публикации приложения.

Workflow находится в файле:

```text
.github/workflows/ci.yml
```

### CI — Continuous Integration

При изменениях в репозитории выполняются:

1. Установка зависимостей.
2. Проверка кода через Ruff.
3. Запуск тестов через Pytest.

Локальная проверка:

```bash
uv sync
uv run ruff check .
uv run pytest -v
```

### CD — Continuous Delivery

После успешного выполнения проверок в ветке `main` происходит:

1. Сборка Docker-образа.
2. Авторизация в GHCR.
3. Публикация Docker-образа.

При создании Git-тега формируется версионированный образ.

```mermaid
flowchart LR
    Commit --> Ruff
    Ruff --> Pytest
    Pytest --> Build[Docker Build]
    Build --> GHCR
```

### Дополнительные материалы

- [GitHub Actions](https://github.com/mira973/guestbook-capstone/actions)
- [История изменений](CHANGELOG.md)
- [Runbook](RUNBOOK.md)

---

<a name="security"></a>
## 15. Безопасность

Конфиденциальные данные хранятся в переменных окружения.

Файл `.env` добавлен в `.gitignore`.

Для настройки проекта предоставляется `.env.example`.

Проверка исключения файла `.env`:

```bash
git check-ignore -v .env
```

Проверка отслеживаемых файлов:

```bash
git ls-files -- .env
```

Поиск потенциальных секретов:

```bash
git --no-pager grep -inE 'password|secret|token|postgresql://' -- . ':!uv.lock'
```

Все найденные совпадения необходимо проверять на наличие реальных секретов. Имена переменных окружения и шаблонные значения не являются секретами.

---

<a name="shutdown"></a>
## 16. Остановка проекта

Остановка контейнеров без удаления данных:

```bash
docker compose down
```

Данные PostgreSQL сохраняются в томе `pgdata`.

Настройки Grafana сохраняются в томе `grafana_data`.

Команда:

```bash
docker compose down -v
```

удаляет контейнеры и связанные тома данных. Не используйте её при обычном перезапуске.

---

## Результат

В рамках проекта реализован полный цикл наблюдаемости приложения:

- Healthchecks.
- Структурированное логирование.
- RED-метрики.
- Мониторинг через Prometheus.
- Визуализация через Grafana.
- Автоматический алертинг.
- Приём уведомлений через webhook.
- Нагрузочное тестирование через k6.
- Автоматизированный CI/CD.
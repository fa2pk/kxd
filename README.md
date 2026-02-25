# Local Data Platform (Postgres + Kafka + Debezium + Airflow + dbt + ClickHouse + Grafana)

Портфолио-проект уровня `end-to-end data platform`, который можно поднять локально через Docker и показать на собеседовании.

## Что демонстрирует проект

- Интеграцию разных типов источников данных:
  - `PostgreSQL` (приложение)
  - API-сервис (`mock-api`)
  - события пользователей (`Kafka`)
  - CSV выгрузки
  - логи (`Promtail -> Loki`)
- Стриминг и CDC:
  - `Kafka`
  - `Kafka Connect`
  - `Debezium` из Postgres
- ETL/ELT:
  - `Airflow` DAG
  - `dbt` модели в ClickHouse
- Хранилище:
  - `ClickHouse` как аналитический DWH
- BI/Observability:
  - `Grafana`
  - `Prometheus`
  - `Loki`

## Архитектура

```mermaid
flowchart LR
    PG[(Postgres App)] -->|CDC via Debezium| KC[Kafka Connect]
    KC --> K[(Kafka)]
    EP[Event Producer] --> K
    CSV[CSV files] --> AF[Airflow DAG]
    API[Mock API] --> AF
    AF --> PG
    AF --> CH[(ClickHouse DWH)]
    K --> CH
    LOG[Log Generator] --> PT[Promtail]
    PT --> LK[Loki]
    PR[Prometheus] --> GF[Grafana]
    LK --> GF
    CH --> GF
```

## Быстрый старт

Требования: `Docker` + `Docker Compose`.

```bash
make up
make init
```

После старта доступны:

- Airflow: `http://localhost:8088` (`admin/admin`)
- Kafka UI: `http://localhost:8080`
- Kafka Connect: `http://localhost:8083`
- ClickHouse HTTP: `http://localhost:8123`
- Grafana: `http://localhost:3000` (`admin/admin`)
- Prometheus: `http://localhost:9090`
- Mock API: `http://localhost:9001/health`

## Что запустить в Airflow

1. Открой DAG `elt_pipeline`.
2. Включи DAG и сделай `Trigger DAG`.
3. DAG выполнит:
   - генерацию данных заказов в Postgres
   - загрузку CSV в Postgres
   - загрузку события из API в Postgres
   - агрегацию в ClickHouse (`dwh.orders_daily`)

## Проверки

Проверка compose-конфига:

```bash
make validate
```

Проверка Debezium коннектора:

```bash
curl -sS http://localhost:8083/connectors/postgres-app-connector/status
```

Проверка данных в ClickHouse:

```bash
docker compose exec clickhouse clickhouse-client \
  --user analyst --password analyst \
  -q "SELECT * FROM dwh.orders_daily ORDER BY day DESC LIMIT 10"
```

Запуск dbt:

```bash
make dbt-run
```

## Структура репозитория

- `docker-compose.yml` - весь локальный стек
- `airflow/dags/` - оркестрация ETL/ELT
- `dbt/` - SQL трансформации
- `infra/kafka-connect/` - конфиг CDC коннектора Debezium
- `infra/clickhouse/init/` - инициализация DWH
- `infra/prometheus`, `infra/loki`, `infra/promtail`, `infra/grafana` - observability
- `services/` - вспомогательные сервисы (mock API, producer, log generator)

## Публикация в GitHub

```bash
git init
git add .
git commit -m "feat: local end-to-end data platform"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

## Что можно улучшить

- Terraform + Kubernetes (Helm + StatefulSet для ClickHouse)
- тесты для Airflow DAG и dbt (`dbt test`, unit tests)
- schema registry + Avro/Protobuf
- data quality слой (Great Expectations)
- production-ready secrets management

.PHONY: up down ps logs init connector dbt-run dbt-test validate

up:
	docker compose up -d --build

down:
	docker compose down -v

ps:
	docker compose ps

logs:
	docker compose logs -f --tail=100

init:
	docker compose up -d postgres-app postgres-airflow kafka debezium-connect clickhouse
	@echo "Waiting for Kafka Connect on :8083..."
	@sleep 8
	./infra/kafka-connect/register-postgres-connector.sh

connector:
	./infra/kafka-connect/register-postgres-connector.sh

dbt-run:
	docker compose exec dbt dbt run --profiles-dir /usr/app

dbt-test:
	docker compose exec dbt dbt test --profiles-dir /usr/app

validate:
	docker compose config >/dev/null
	@echo "docker-compose.yml is valid"

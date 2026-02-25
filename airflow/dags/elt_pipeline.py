from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.providers.http.hooks.http import HttpHook
from airflow.providers.postgres.hooks.postgres import PostgresHook
from clickhouse_driver import Client as ClickHouseClient


def seed_postgres() -> None:
    pg = PostgresHook(postgres_conn_id="postgres_app")
    with pg.get_conn() as conn:
        with conn.cursor() as cur:
            for _ in range(20):
                cur.execute(
                    """
                    INSERT INTO app_orders(user_id, product, amount, status)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        random.randint(1, 200),
                        random.choice(["book", "laptop", "course", "subscription"]),
                        round(random.uniform(10, 800), 2),
                        random.choice(["created", "paid", "cancelled"]),
                    ),
                )
        conn.commit()


def load_csv_to_postgres() -> None:
    pg = PostgresHook(postgres_conn_id="postgres_app")
    csv_path = Path("/opt/project/data/csv/users.csv")
    with pg.get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE csv_users")
            with csv_path.open("r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    cur.execute(
                        "INSERT INTO csv_users(user_id, email, city) VALUES (%s, %s, %s)",
                        (int(row["user_id"]), row["email"], row["city"]),
                    )
        conn.commit()


def fetch_api_event_to_postgres() -> None:
    pg = PostgresHook(postgres_conn_id="postgres_app")
    http = HttpHook(method="GET", http_conn_id="mock_api")
    response = http.run("/events/latest")
    response.raise_for_status()
    payload = response.json()

    with pg.get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO api_events(event_id, event_type, user_id, event_time)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    payload["event_id"],
                    payload["event_type"],
                    payload["user_id"],
                    payload["event_time"],
                ),
            )
        conn.commit()


def aggregate_to_clickhouse() -> None:
    pg = PostgresHook(postgres_conn_id="postgres_app")
    with pg.get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    DATE(created_at) AS day,
                    COUNT(*) AS orders_count,
                    COUNT(DISTINCT user_id) AS users_count
                FROM app_orders
                GROUP BY 1
                ORDER BY 1
                """
            )
            rows = cur.fetchall()

    ch = ClickHouseClient(
        host="clickhouse",
        port=9000,
        user="analyst",
        password="analyst",
        database="dwh",
    )
    ch.execute("TRUNCATE TABLE IF EXISTS orders_daily")
    if rows:
        ch.execute("INSERT INTO orders_daily(day, orders_count, users_count) VALUES", rows)


with DAG(
    dag_id="elt_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="*/10 * * * *",
    catchup=False,
    default_args={"owner": "data-platform", "retries": 1, "retry_delay": timedelta(minutes=1)},
    tags=["etl", "cdc", "clickhouse"],
) as dag:
    seed = seed_postgres
    csv_load = load_csv_to_postgres
    api_load = fetch_api_event_to_postgres
    agg = aggregate_to_clickhouse

    seed_task = dag.task(task_id="seed_postgres")(seed)
    csv_task = dag.task(task_id="load_csv_to_postgres")(csv_load)
    api_task = dag.task(task_id="fetch_api_event_to_postgres")(api_load)
    agg_task = dag.task(task_id="aggregate_to_clickhouse")(agg)

    [seed_task, csv_task, api_task] >> agg_task

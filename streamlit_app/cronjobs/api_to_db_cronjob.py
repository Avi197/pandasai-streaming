import os
import logging
from typing import List, Dict, Optional

import psycopg2
from psycopg2.extras import execute_values
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

# Import your existing API function
# from your_module import call_data_api_dsb09

def call_data_api_dsb09(
    relation_code: str,
    fields: List[str],
    sale_ids: List[str],
    page_size: int = 200
) -> Optional[List[Dict]]:
    """
    Gọi API phân trang để lấy dữ liệu khách hàng.
    """
    import time
    import requests

    url = os.getenv('API_URL', 'https://data-report-api-uat.vndirect.com.vn/private/ca/filter')
    headers = {
        'Content-Type': 'application/json',
        'api-key': os.getenv('API_KEY'),
        'Cookie': os.getenv('API_COOKIE')
    }

    all_items: List[Dict] = []
    page_index = 1

    while True:
        payload = {
            "saleIds": sale_ids,
            "relationCode": relation_code,
            "q": "*:*",
            "fields": fields,
            "sortBy": "custid",
            "sort": "ASC",
            "pageIndex": page_index,
            "pageSize": page_size
        }
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
        except requests.RequestException as e:
            logging.error(f"API error on page {page_index}: {e}")
            return None

        data = response.json()
        page_items = data.get("pageItems", [])
        all_items.extend(page_items)
        logging.info(f"Fetched page {page_index} with {len(page_items)} records.")

        if page_index >= data.get("pagesAvailable", 0):
            break

        page_index += 1
        time.sleep(0.1)

    logging.info(f"Total records fetched: {len(all_items)}")
    return all_items


def upsert_records(records: List[Dict], batch_size: int = 1000) -> None:
    """
    Bulk upsert into PostgreSQL using psycopg2 and ON CONFLICT.
    """
    if not records:
        logging.info("No records to upsert.")
        return

    # Database connection params from environment
    db_params = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '5432')),
        'dbname': os.getenv('DB_NAME'),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD')
    }

    conn = psycopg2.connect(**db_params)
    cursor = conn.cursor()

    # Prepare insert
    table = os.getenv('DB_TABLE', 'dsb09_data')
    columns = list(records[0].keys())
    pk = os.getenv('DB_PRIMARY_KEY', 'custid')

    cols_sql = ', '.join(columns)
    update_sql = ', '.join([f"{col}=EXCLUDED.{col}" for col in columns if col != pk])
    insert_sql = (
        f"INSERT INTO {table} ({cols_sql}) VALUES %s "
        f"ON CONFLICT ({pk}) DO UPDATE SET {update_sql};"
    )

    # Batch execution
    for i in range(0, len(records), batch_size):
        batch = records[i:i + batch_size]
        values = [[r.get(col) for col in columns] for r in batch]
        execute_values(cursor, insert_sql, values)
        conn.commit()
        logging.info(f"Upserted batch {i // batch_size + 1}: {len(batch)} records.")

    cursor.close()
    conn.close()


def update_job():
    """Fetch data from API and upsert into Postgres."""
    logging.info("Starting daily API→DB update job...")
    # Parameters (can be set via env vars)
    relation_code = os.getenv('RELATION_CODE', 'CAREBY')
    fields = os.getenv('FIELDS', 'custid,name,email').split(',')
    sale_ids = os.getenv('SALE_IDS', '').split(',')  # e.g. 'S001,S002'

    records = call_data_api_dsb09(relation_code, fields, sale_ids)
    if records is None:
        logging.error("No data fetched; skipping upsert.")
        return

    upsert_records(records)
    logging.info("Daily update job completed.")


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s'
    )

    scheduler = BlockingScheduler(timezone=os.getenv('TZ', 'Asia/Ho_Chi_Minh'))
    # Schedule job daily at 02:00
    scheduler.add_job(
        update_job,
        CronTrigger(hour=2, minute=0)
    )

    logging.info("Scheduler started, waiting for daily job at 02:00.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logging.info("Scheduler stopped.")

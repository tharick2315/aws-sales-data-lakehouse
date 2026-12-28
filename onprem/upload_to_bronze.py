"""Runs on the on-prem server: exports MySQL + CSV data to S3 Bronze."""
import csv
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import boto3
import mysql.connector

BUCKET = os.environ["BUCKET"]
COLUMNS = ["id", "customer", "product", "quantity", "price", "created_at"]


def export_orders(path):
    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.environ["MYSQL_PASSWORD"],
        database="shop_db",
    )
    try:
        cur = conn.cursor()
        cur.execute(f"SELECT {', '.join(COLUMNS)} FROM orders ORDER BY id")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(COLUMNS)
            while rows := cur.fetchmany(5000):
                writer.writerows(rows)
    finally:
        conn.close()


def main():
    session = boto3.Session(profile_name=os.getenv("AWS_PROFILE", "onprem"),
                            region_name="ap-south-1")
    s3 = session.client("s3")
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%S")
    day = now.strftime("%Y-%m-%d")

    with tempfile.TemporaryDirectory() as tmp:
        orders = Path(tmp) / "orders.csv"
        export_orders(orders)
        files = {"orders": orders,
                 "products": Path(__file__).with_name("products.csv")}
        for name, path in files.items():
            key = f"bronze/{name}/load_date={day}/{name}_{stamp}.csv"
            s3.upload_file(str(path), BUCKET, key)
            print("uploaded", key)


if __name__ == "__main__":
    main()

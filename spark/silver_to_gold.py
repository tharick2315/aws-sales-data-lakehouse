"""Silver -> Gold (business summaries)."""
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

base = f"s3a://{sys.argv[1]}"
spark = SparkSession.builder.appName("SilverToGold").getOrCreate()

orders = spark.read.parquet(f"{base}/silver/orders/")
products = spark.read.parquet(f"{base}/silver/products/")

sales = (orders.join(products, "product", "left")
         .fillna("Unknown", ["category"])
         .withColumn("order_date", F.to_date("created_at"))
         .withColumn("revenue", F.col("quantity") * F.col("price")))


def summarise(*keys):
    return sales.groupBy(*keys).agg(
        F.count("*").alias("total_orders"),
        F.sum("quantity").alias("total_quantity"),
        F.sum("revenue").cast("decimal(18,2)").alias("total_revenue"),
    )


summarise("order_date").write.mode("overwrite").parquet(f"{base}/gold/daily_sales/")
summarise("product", "category").write.mode("overwrite").parquet(f"{base}/gold/product_sales/")
spark.stop()

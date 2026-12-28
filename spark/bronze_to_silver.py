"""Bronze (raw CSV) -> Silver (clean, deduplicated Parquet)."""
import sys

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

base = f"s3a://{sys.argv[1]}"
spark = SparkSession.builder.appName("BronzeToSilver").getOrCreate()


def read(name, schema):
    return (spark.read.option("header", True).schema(schema)
            .csv(f"{base}/bronze/{name}/")
            .withColumn("source_file", F.input_file_name()))


def latest(df, key):
    """Keep the row from the newest upload for each key."""
    window = Window.partitionBy(key).orderBy(F.col("source_file").desc())
    return (df.withColumn("rn", F.row_number().over(window))
            .filter("rn = 1").drop("rn", "source_file"))


orders = read("orders", "id LONG, customer STRING, product STRING, "
                        "quantity INT, price DECIMAL(10,2), created_at TIMESTAMP")
orders = (latest(orders.dropna(), "id")
          .filter("quantity > 0 AND price > 0")
          .withColumn("product", F.initcap(F.trim("product"))))

products = read("products", "product STRING, category STRING").dropna()
products = latest(products.withColumn("product", F.initcap(F.trim("product"))),
                  "product")

orders.write.mode("overwrite").parquet(f"{base}/silver/orders/")
products.write.mode("overwrite").parquet(f"{base}/silver/products/")
spark.stop()

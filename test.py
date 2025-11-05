from pyspark.sql import SparkSession
from pyspark.sql.functions import expr

spark = (
    SparkSession.builder
    .appName("YouTubeDataProcessor")
    .getOrCreate()
)

# Read CSV (handles multiline safely)
df = spark.read.csv("raw/videos.csv", header=True, inferSchema=False, multiLine=True, quote='"', escape='"')

# Safely attempt to cast to timestamp
df = df.withColumn("published_at_ts", expr("try_cast(published_at as timestamp)"))

# Filter rows where conversion failed (invalid timestamps)
invalid_rows = df.filter("published_at_ts IS NULL AND published_at IS NOT NULL")

invalid_rows.select("published_at").show(20, truncate=False)

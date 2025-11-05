from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, dayofweek, hour, lit, expr
)

class PySparkProcessor:
    def __init__(self, master: str = "local[*]"):
        self.spark = (
            SparkSession.builder
            .appName("YouTubeDataProcessor")
            .master(master)
            .config("spark.jars.packages", "org.postgresql:postgresql:42.6.0")
            .config("spark.driver.memory", "1g")
            .config("spark.executor.memory", "1g")
            .config("spark.executor.cores", "1")
            .getOrCreate()
        )

    def load_raw_csv(self, path: str):
        print(f"Loading raw data from {path} ...")
        return (
            self.spark.read.csv(path, header=True, inferSchema=True, multiLine=True)
        )
    
    def clean_and_transform(self, df):
        print("Cleaning and transforming data...")
        df_clean = (
            df
            .withColumn("view_count", expr("try_cast(view_count as int)"))
            .withColumn("like_count", expr("try_cast(like_count as int)"))
            .withColumn("comment_count", expr("try_cast(comment_count as int)"))
            .withColumn("published_at", expr("try_cast(published_at as timestamp)"))
            
            .withColumn(
                "engagement_rate",
                (col("like_count") + col("comment_count")) /
                when(col("view_count").isNull() | (col("view_count") == 0), lit(1)).otherwise(col("view_count"))
            )
            
            .withColumn("publish_day", when(col("published_at").isNotNull(), dayofweek("published_at")))
            .withColumn("publish_hour", when(col("published_at").isNotNull(), hour("published_at")))
        )
        
        return df_clean

    def save_to_postgres(self, df, jdbc_url, table_name, user, password):
        print(f"Saving DataFrame to PostgreSQL table '{table_name}' ...")
        (
            df.write
            .format("jdbc")
            .option("url", jdbc_url)
            .option("dbtable", table_name)
            .option("user", user)
            .option("password", password)
            .option("driver", "org.postgresql.Driver")
            .mode("overwrite")
            .save()
        )
        print("✅ Data saved successfully to PostgreSQL")

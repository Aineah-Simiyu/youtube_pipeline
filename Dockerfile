# Dockerfile
FROM apache/airflow:2.9.0-python3.12

# Switch to root to install system dependencies
USER root

# Install OpenJDK 17 (required for PySpark 4.0.1)
RUN apt-get update -qq && \
    apt-get install -y --no-install-recommends openjdk-17-jre-headless && \
    rm -rf /var/lib/apt/lists/*

# Set JAVA_HOME (critical for PySpark)
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64

# Switch back to airflow user
USER airflow

# Install Python dependencies
COPY req.txt /req.txt
COPY pyspark-4.0.1.tar.gz /tmp/pyspark-4.0.1.tar.gz
RUN pip install --no-cache-dir /tmp/pyspark-4.0.1.tar.gz -r /req.txt
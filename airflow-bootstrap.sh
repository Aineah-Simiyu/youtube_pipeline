#!/usr/bin/env bash
set -e

# Wait for Postgres
until pg_isready -h postgres -p 5432; do
  echo "⏳ waiting for postgres …"
  sleep 2
done

# Set up Airflow DB permissions
psql -h postgres -U postgres -d "${AIRFLOW_DB}" -c "GRANT ALL ON SCHEMA public TO ${AIRFLOW_USER};"
psql -h postgres -U postgres -d "${AIRFLOW_DB}" -c "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO ${AIRFLOW_USER};"
psql -h postgres -U postgres -d "${AIRFLOW_DB}" -c "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO ${AIRFLOW_USER};"

# Initialize Airflow DB
airflow db migrate

# Create admin user if missing
if ! airflow users list | grep -q '^1.*admin'; then
  airflow users create \
    --username admin \
    --password admin \
    --firstname Admin \
    --lastname User \
    --email admin@example.com \
    --role Admin
fi

exec airflow "$@"
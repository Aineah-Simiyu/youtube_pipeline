CREATE USER airflow WITH PASSWORD 'airflow';
CREATE DATABASE airflow;
GRANT ALL PRIVILEGES ON DATABASE airflow TO airflow;
GRANT ALL PRIVILEGES ON DATABASE airflow TO postgres;
ALTER ROLE airflow SET search_path = public;

CREATE USER youtube_user WITH PASSWORD 'password';
CREATE DATABASE youtube_db;
GRANT ALL PRIVILEGES ON DATABASE youtube_db TO youtube_user;
GRANT ALL PRIVILEGES ON DATABASE youtube_db TO postgres;
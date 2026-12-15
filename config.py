import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import pool
import logging
from logging.handlers import RotatingFileHandler


load_dotenv()


required_variables = [
    "DB_HOST",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "DB_PORT"
]

missing_variables = [
    variable for variable in required_variables
    if not os.getenv(variable)
]

if missing_variables:
    raise RuntimeError(
        f"Missing database configuration: {', '.join(missing_variables)}"
    )


connection_pool = psycopg2.pool.SimpleConnectionPool(
    minconn=1,
    maxconn=5,

    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    port=os.getenv("DB_PORT"),

    connect_timeout=5,
    options="-c statement_timeout=5000"
)

os.makedirs("logs", exist_ok=True)

file_handler = RotatingFileHandler(
    "logs/app.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=3
)

file_handler.setFormatter(logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
))

logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler]
)

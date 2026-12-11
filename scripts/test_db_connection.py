"""Quick test: can Python connect to the bankinsight PostgreSQL database?"""

import os

import psycopg
from dotenv import load_dotenv

# Read DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD from the .env file
load_dotenv()

host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
dbname = os.getenv("DB_NAME")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")

try:
    with psycopg.connect(
        host=host, port=port, dbname=dbname, user=user, password=password
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            row = cur.fetchone()
            print("Connected to database:", dbname)
            print("Server version:", row[0])
except Exception as error:
    print("Connection failed.")
    print("Reason:", error)
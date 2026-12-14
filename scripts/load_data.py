"""Load data/raw/banking_operations_01.csv into the raw.trades table."""

import csv
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Read DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD from the .env file
load_dotenv()

# Project root = the folder above "scripts"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "banking_operations_01.csv"


def main():
    if not CSV_PATH.exists():
        print("CSV file not found:", CSV_PATH)
        print("Put banking_operations_01.csv inside data/raw/ and try again.")
        return

    # Read only the header line to get the column names
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        columns = next(csv.reader(f))
    column_list = ", ".join(columns)
    print("CSV columns found:", len(columns))

    copy_sql = (
        f"COPY raw.trades ({column_list}) "
        "FROM STDIN WITH (FORMAT csv, HEADER true)"
    )

    try:
        with psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
        ) as conn:
            with conn.cursor() as cur:
                # Empty the table first so the script can be run again safely
                cur.execute("TRUNCATE TABLE raw.trades;")

                # Stream the file into PostgreSQL in chunks
                with open(CSV_PATH, "rb") as f:
                    with cur.copy(copy_sql) as copy:
                        while chunk := f.read(1024 * 1024):
                            copy.write(chunk)

                cur.execute("SELECT COUNT(*) FROM raw.trades;")
                total = cur.fetchone()[0]
                print("Rows loaded into raw.trades:", total)
            # The "with psycopg.connect" block saves (commits) the data on success
    except Exception as error:
        print("Load failed.")
        print("Reason:", error)


if __name__ == "__main__":
    main()
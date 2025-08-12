import os
import sys
import pg8000
from pathlib import Path

HOST = os.getenv("PGHOST", "127.0.0.1")
PORT = int(os.getenv("PGPORT", "5432"))
USER = os.getenv("PGUSER", "postgres")
PASSWORD = os.getenv("PGPASSWORD", "")
DBNAME = os.getenv("PGDBNAME", "airline")

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "airline-data" / "01_schema.sql"

if not PASSWORD:
    print("ERROR: PGPASSWORD environment variable is not set.")
    sys.exit(1)

print(f"Connecting to Postgres on {HOST}:{PORT} as {USER}...")

# Connect to the default 'postgres' database to create our target DB if needed
conn_admin = pg8000.connect(database="postgres", user=USER, password=PASSWORD, host=HOST, port=PORT)
conn_admin.autocommit = True  # Ensure CREATE DATABASE is executed immediately
try:
    try:
        conn_admin.run(f"CREATE DATABASE {DBNAME};")
        print(f"Created database '{DBNAME}'.")
    except Exception as e:
        msg = str(e).lower()
        if "already exists" in msg:
            print(f"Database '{DBNAME}' already exists.")
        else:
            raise
finally:
    conn_admin.close()

# Connect to the target database and apply schema
print(f"Applying schema from {SCHEMA_PATH} to database '{DBNAME}'...")
conn = pg8000.connect(database=DBNAME, user=USER, password=PASSWORD, host=HOST, port=PORT)
cur = conn.cursor()
try:
    sql_text = SCHEMA_PATH.read_text(encoding="utf-8")
    # Remove single-line comments and split into statements
    lines = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            continue
        lines.append(line)
    cleaned = "\n".join(lines)
    # Split on semicolons; execute non-empty statements
    for stmt in cleaned.split(";"):
        stmt = stmt.strip()
        if not stmt:
            continue
        cur.execute(stmt)
    conn.commit()
    print("Schema applied successfully.")
finally:
    cur.close()
    conn.close()

print("Done.") 
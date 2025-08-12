import os
import sys
import pg8000

HOST = os.getenv("PGHOST", "127.0.0.1")
PORT = int(os.getenv("PGPORT", "5432"))
USER = "postgres"
NEW_PASSWORD = os.getenv("NEW_PGPASSWORD", "")

if not NEW_PASSWORD:
    print("ERROR: Set NEW_PGPASSWORD environment variable to the new password you want.")
    sys.exit(1)

print(f"Connecting to {HOST}:{PORT} as {USER} (requires trust auth enabled temporarily)...")
conn = pg8000.connect(database="postgres", user=USER, host=HOST, port=PORT)
cur = conn.cursor()
try:
    cur.execute("ALTER USER postgres PASSWORD %s;", (NEW_PASSWORD,))
    conn.commit()
    print("Password updated successfully.")
finally:
    cur.close()
    conn.close() 
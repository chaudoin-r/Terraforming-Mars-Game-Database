import sqlite3

conn = sqlite3.connect(r'C:\Users\rmcot\Documents\Terraforming Mars\terraforming_mars.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("TABLES:", tables)

for table in tables:
    tname = table[0]
    cursor.execute(f"PRAGMA table_info({tname})")
    cols = cursor.fetchall()
    print(f"\n--- {tname} ---")
    for col in cols:
        print(col)
    cursor.execute(f"SELECT COUNT(*) FROM {tname}")
    count = cursor.fetchone()[0]
    print(f"  Row count: {count}")

conn.close()

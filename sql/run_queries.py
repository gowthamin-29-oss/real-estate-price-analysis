
import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[1] / "database" / "real_estate.db"
sql_path = Path(__file__).with_name("queries.sql")

conn = sqlite3.connect(db_path)

sql = sql_path.read_text(encoding="utf-8")

for i, statement in enumerate(sql.split(";"), 1):
    statement = statement.strip()

    if not statement:
        continue

    cursor = conn.execute(statement)

    if cursor.description:
        print(f"\nQUERY {i}")
        print([column[0] for column in cursor.description])

        for row in cursor.fetchall():
            print(row)

conn.close()

print("\nAll SQL queries executed successfully!")

"""Turn bincom_test.sql (MySQL) into db.sqlite3 for Django. Run once."""
import re, sqlite3
from pathlib import Path

here = Path(__file__).parent
sql = (here / "bincom_test.sql").read_text(errors="replace").replace("\r\n", "\n")
db = sqlite3.connect(here / "db.sqlite3")

for table, body in re.findall(r"CREATE TABLE IF NOT EXISTS `(\w+)` \((.*?)\n\) ENGINE", sql, re.S):
    cols = []
    for name, kind in re.findall(r"^\s*`(\w+)` (\w+)", body, re.M):
        if "AUTO_INCREMENT" in re.search(rf"`{name}`.*", body).group():
            cols.append(f'"{name}" integer PRIMARY KEY AUTOINCREMENT')
        else:
            cols.append(f'"{name}" {"integer" if "int" in kind else "text"}')
    db.execute(f"DROP TABLE IF EXISTS {table}")
    db.execute(f"CREATE TABLE {table} ({', '.join(cols)})")

for statement in re.findall(r"^INSERT INTO .*?\);$", sql, re.S | re.M):
    db.execute(statement.replace("\\'", "''").replace("'0000-00-00 00:00:00'", "NULL"))
db.commit()
print("db.sqlite3 created")

import sqlite3, pathlib, pandas as pd
def build(root, raw, tables):
    db = sqlite3.connect(root / "data" / "project.db")
    for t in raw:
        pd.read_csv(root / "data" / "raw" / f"{t}.csv", low_memory=False).to_sql("raw_" + t, db, index=False, if_exists="replace")
    db.executescript((root / "sql" / "01_clean.sql").read_text())
    for t in tables:
        d = pd.read_sql(f"SELECT * FROM {t}", db)
        d.to_csv(root / "data" / "clean" / f"{t}.csv", index=False)
        print(t, d.shape)
    for q in (root / "sql" / "02_analysis.sql").read_text().split(";"):
        if q.strip():
            print(pd.read_sql(q, db).to_string(index=False), "\n")
    return db

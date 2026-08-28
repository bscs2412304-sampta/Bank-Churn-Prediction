import pandas as pd
import sqlite3

print("⌛ Loading transactions.csv into SQLite database...")

csv_file = "transactions.csv"
conn = sqlite3.connect("bank_aml.db")

chunksize = 100000
for i, chunk in enumerate(pd.read_csv(csv_file, chunksize=chunksize)):
    chunk.columns = chunk.columns.str.lower()
    if i == 0:
        chunk.to_sql("raw_transactions", conn, if_exists="replace", index=False)
    else:
        chunk.to_sql("raw_transactions", conn, if_exists="append", index=False)
    print(f"  --> Loaded chunk {i+1} ({chunksize * (i+1)} rows)...")

conn.close()
print("✅ Success! 'bank_aml.db' database created and 'raw_transactions' table populated.")
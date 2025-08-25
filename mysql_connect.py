import pandas as pd
import sqlite3

# Load dataset
df = pd.read_csv("Orders.csv", encoding="latin-1")

# Create SQLite database (file will be created if not exists)
conn = sqlite3.connect("mydata.db")

# Write dataframe into SQLite table
df.to_sql("mytable", conn, if_exists="replace", index=False)

conn.close()
print("Data inserted into mydata.db ✅")

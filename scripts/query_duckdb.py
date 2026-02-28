import duckdb

# Connect to the database file (same path as in profiles.yml)
conn = duckdb.connect('revenue_forecasting.duckdb')

# List all tables
print("Tables in database:")
print(conn.execute("SHOW TABLES;").fetchall())

# Query the monthly_gtm_metrics table
print("\nmonthly_gtm_metrics:")
result = conn.execute("SELECT * FROM monthly_gtm_metrics;").fetchdf()
print(result)

conn.close()

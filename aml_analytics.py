import sqlite3
import pandas as pd

print("🔍 Running AML Detection Analytics Rules...\n")

# Database connection
conn = sqlite3.connect("bank_aml.db")

# 1. SQL Rule: Detect Structuring (Transactions between $9,000 and $10,000)
query_structuring = """
SELECT 
    nameorig AS customer_id,
    type AS transaction_type,
    amount,
    namedest AS recipient_id,
    isfraud
FROM raw_transactions
WHERE amount >= 9000 AND amount < 10000
ORDER BY amount DESC
LIMIT 10;
"""

print("--- [RULE 1: SUSPECTED STRUCTURING / SMURFING] ---")
df_structuring = pd.read_sql_query(query_structuring, conn)
print(df_structuring)

# 2. SQL Rule: Summary of Actual Fraud Cases by Transaction Type
query_fraud_summary = """
SELECT 
    type AS transaction_type,
    COUNT(*) AS total_transactions,
    SUM(isfraud) AS total_fraud_cases,
    ROUND(AVG(amount), 2) AS avg_fraud_amount
FROM raw_transactions
WHERE isfraud = 1
GROUP BY type;
"""

print("\n--- [RULE 2: CONFIRMED FRAUD BREAKDOWN BY TYPE] ---")
df_fraud_summary = pd.read_sql_query(query_fraud_summary, conn)
print(df_fraud_summary)

conn.close()
print("\n✅ AML Analytics Rule Execution Completed!")
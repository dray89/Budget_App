"""Verify database import."""
import sqlite3

conn = sqlite3.connect('budget_data.db')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM transactions')
print(f'Total transactions: {cursor.fetchone()[0]}')

cursor.execute('SELECT date, merchant_name, amount, category_primary FROM transactions ORDER BY date DESC LIMIT 10')
print('\nMost recent 10 transactions:')
for row in cursor.fetchall():
    merchant = row[1][:30] if row[1] else 'N/A'
    print(f'  {row[0]} | {merchant:30s} | ${row[2]:8.2f} | {row[3]}')

conn.close()

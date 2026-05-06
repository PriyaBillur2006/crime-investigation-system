import sqlite3
import os

DB_FILE = 'crime_system.db'
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

try:
    cursor.execute('INSERT INTO users (username, password, role, full_name, email, phone, location) VALUES (?, ?, ?, ?, ?, ?, ?)', 
                   ('testuser', 'testpass', 'public', 'Test User', 'test@example.com', '12345', 'Test Loc'))
    conn.commit()
    print("Success")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()

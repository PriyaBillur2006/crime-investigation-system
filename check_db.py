import sqlite3
conn = sqlite3.connect('crime_system.db')
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cursor.fetchall()]
print('Tables:', tables)
cursor.execute("SELECT username, role FROM users")
users = cursor.fetchall()
print('Users:', users)
conn.close()

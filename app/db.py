import sqlite3
import os

DB_FILE = os.path.join(os.path.dirname(__file__), '..', 'crime_system.db')

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

class CursorWrapper:
    def __init__(self, cursor):
        self.cursor = cursor
    def execute(self, sql, params=()):
        sql = sql.replace('%s', '?')
        return self.cursor.execute(sql, params)
    def fetchone(self):
        return self.cursor.fetchone()
    def fetchall(self):
        return self.cursor.fetchall()
    
    @property
    def lastrowid(self):
        return self.cursor.lastrowid
        
    @property
    def rowcount(self):
        return self.cursor.rowcount
        
    def close(self):
        self.cursor.close()

def get_cursor(conn, dictionary=True):
    return CursorWrapper(conn.cursor())

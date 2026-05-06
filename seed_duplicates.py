import sqlite3
import os

DB_FILE = 'crime_system.db'

def seed_duplicates():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Insert two similar complaints
    cursor.execute("""
        INSERT INTO complaints (user_id, title, description, location, category_id, status, priority_level) VALUES 
        (4, 'Black SUV Stolen', 'My black SUV was stolen from the supermarket parking lot.', 'Supermarket Lot', 1, 'Pending', 'High'),
        (4, 'SUV Theft at Supermarket', 'Someone took my black SUV while I was shopping.', 'Supermarket Lot', 1, 'Pending', 'High')
    """)
    
    conn.commit()
    conn.close()
    print("Seeded duplicate complaints successfully.")

if __name__ == "__main__":
    seed_duplicates()

import sqlite3
import random

DB_FILE = 'crime_system.db'

def seed_coordinates():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Base coordinates (Bengaluru area)
    base_lat = 12.9716
    base_lng = 77.5946
    
    # Update existing complaints
    cursor.execute("SELECT id FROM complaints")
    complaints = cursor.fetchall()
    for c in complaints:
        lat = base_lat + random.uniform(-0.05, 0.05)
        lng = base_lng + random.uniform(-0.05, 0.05)
        cursor.execute("UPDATE complaints SET lat = ?, lng = ? WHERE id = ?", (lat, lng, c[0]))
    
    # Add some new "Hotspot" complaints
    hotspots = [
        ('Gang Robbery', 'Armed group at warehouse.', 'Industrial Zone A', 1, 'High', 12.98, 77.61),
        ('Digital Fraud Ring', 'Cyber cafe used for phishing.', 'Tech Park North', 3, 'Medium', 12.95, 77.58),
        ('Illegal Street Race', 'Multiple vehicles involved.', 'Outer Ring Road', 2, 'Low', 13.01, 77.65)
    ]
    
    for title, desc, loc, cat, prio, lat, lng in hotspots:
        cursor.execute("""
            INSERT INTO complaints (user_id, title, description, location, category_id, status, priority_level, lat, lng) 
            VALUES (4, ?, ?, ?, ?, 'Pending', ?, ?, ?)
        """, (title, desc, loc, cat, prio, lat, lng))
    
    conn.commit()
    conn.close()
    print("Geographic data seeded successfully.")

if __name__ == "__main__":
    seed_coordinates()

import sqlite3

DB_FILE = 'crime_system.db'

def migrate():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create Checklist Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS case_checklist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER,
            step_text TEXT NOT NULL,
            is_completed INTEGER DEFAULT 0,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
        )
    """)
    
    # Create Case-Suspect Link Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS case_suspects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER,
            suspect_id INTEGER,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
            FOREIGN KEY (suspect_id) REFERENCES suspects(id) ON DELETE CASCADE
        )
    """)
    
    # Seed some default steps for existing complaints
    cursor.execute("SELECT id FROM complaints")
    complaints = cursor.fetchall()
    steps = [
        "Secure the crime scene and establish perimeter",
        "Initial witness interviews and statement recording",
        "Collect and log physical evidence",
        "Review local CCTV and surveillance footage",
        "Draft and file official FIR document"
    ]
    
    for c in complaints:
        # Only add if not already present
        cursor.execute("SELECT COUNT(*) FROM case_checklist WHERE complaint_id = ?", (c[0],))
        if cursor.fetchone()[0] == 0:
            for s in steps:
                cursor.execute("INSERT INTO case_checklist (complaint_id, step_text) VALUES (?, ?)", (c[0], s))
    
    conn.commit()
    conn.close()
    print("Database migrated with investigation toolkit tables.")

if __name__ == "__main__":
    migrate()

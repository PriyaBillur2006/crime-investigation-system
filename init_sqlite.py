import sqlite3
import os

DB_FILE = 'crime_system.db'

def init_db():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Create Tables
    schema = [
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT,
            email TEXT,
            phone TEXT,
            location TEXT,
            batch_number TEXT,
            lat REAL,
            lng REAL,
            profile_image TEXT DEFAULT 'default_profile.png',
            is_verified INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
        """,
        """
        CREATE TABLE complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            location TEXT,
            lat REAL,
            lng REAL,
            category_id INTEGER,
            status TEXT DEFAULT 'Pending',
            priority_level TEXT DEFAULT 'Low',
            incident_time TEXT,
            evidence_image TEXT,
            fake_score INTEGER DEFAULT 0,
            assigned_officer_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
            FOREIGN KEY (assigned_officer_id) REFERENCES users(id) ON DELETE SET NULL
        )
        """,
        """
        CREATE TABLE firs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER,
            police_id INTEGER,
            description TEXT,
            section_act TEXT,
            approved_by_authority INTEGER,
            filed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
            FOREIGN KEY (police_id) REFERENCES users(id) ON DELETE SET NULL,
            FOREIGN KEY (approved_by_authority) REFERENCES users(id) ON DELETE SET NULL
        )
        """,
        """
        CREATE TABLE csrs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER,
            police_id INTEGER,
            description TEXT,
            filed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
            FOREIGN KEY (police_id) REFERENCES users(id) ON DELETE SET NULL
        )
        """,
        """
        CREATE TABLE case_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER,
            update_text TEXT NOT NULL,
            updated_by INTEGER,
            is_internal INTEGER DEFAULT 0,
            evidence_image TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
            FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
        )
        """,
        """
        CREATE TABLE evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER,
            file_path TEXT NOT NULL,
            file_type TEXT,
            uploaded_by INTEGER,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
            FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE SET NULL
        )
        """,
        """
        CREATE TABLE activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """,
        """
        CREATE TABLE notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """,
        """
        CREATE TABLE suspects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            alias TEXT,
            crime_history TEXT,
            risk_level TEXT DEFAULT 'Low',
            last_seen TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE crime_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            description TEXT,
            location TEXT,
            status TEXT,
            date_committed DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
        )
        """
    ]

    for statement in schema:
        cursor.execute(statement)

    # Seed Data
    cursor.execute("INSERT INTO categories (name) VALUES ('Theft'), ('Assault'), ('Cyber Crime'), ('Fraud'), ('Homicide')")
    
    cursor.execute("""
        INSERT INTO users (username, password, role, full_name, email, is_verified) 
        VALUES ('admin', 'admin123', 'admin', 'System Administrator', 'admin@cis.com', 1)
    """)
    
    cursor.execute("""
        INSERT INTO users (username, password, role, full_name, email, location, is_verified) 
        VALUES ('police_officer', 'police123', 'police', 'Officer John Doe', 'john@police.com', 'Downtown', 1)
    """)

    cursor.execute("""
        INSERT INTO users (username, password, role, full_name, email, location, is_verified) 
        VALUES ('authority_boss', 'boss123', 'authority', 'Chief Commander', 'chief@cis.com', 'HQ', 1)
    """)
    
    cursor.execute("""
        INSERT INTO users (username, password, role, full_name, email, location, is_verified) 
        VALUES ('citizen_jane', 'user123', 'public', 'Jane Smith', 'jane@mail.com', 'North Side', 1)
    """)

    cursor.execute("""
        INSERT INTO suspects (name, alias, crime_history, risk_level, last_seen) VALUES 
        ('Victor "Ghost" Vance', 'The Specter', 'Multiple counts of cyber espionage and data theft.', 'Critical', 'Sector 4 Metro'),
        ('Marcus Thorne', 'The Hammer', 'Extortion and organized racketeering.', 'High', 'Downtown Industrial'),
        ('Elena Rossi', 'Viper', 'Grand larceny and high-stakes fraud.', 'Medium', 'North Side Docks')
    """)

    # Seed Sample Complaints
    cursor.execute("""
        INSERT INTO complaints (user_id, title, description, location, category_id, status, priority_level) VALUES 
        (4, 'Suspicious Activity near Bank', 'Group of individuals loitering near the main vault entrance after hours.', 'Downtown Financial District', 1, 'Investigating', 'High'),
        (4, 'Stolen Bicycle', 'Mountain bike taken from front porch between 2 PM and 5 PM.', 'North Side Residential', 1, 'Pending', 'Low'),
        (NULL, 'Cyber Attack Report', 'Massive DDoS attack on local infrastructure detected.', 'Central Server Hub', 3, 'Pending', 'High')
    """)

    conn.commit()
    conn.close()
    print("SQLite database initialized successfully.")

if __name__ == "__main__":
    init_db()

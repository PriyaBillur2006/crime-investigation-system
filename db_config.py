import MySQLdb

def get_db_connection():
    # Update these credentials based on your local MySQL setup
    return MySQLdb.connect(
        host="localhost",
        user="root",
        passwd="",
        db="crime_system",
        charset='utf8mb4'
    )

def init_db():
    try:
        conn = MySQLdb.connect(host="localhost", user="root", passwd="")
        cursor = conn.cursor()
        with open('database.sql', 'r') as f:
            sql_commands = f.read().split(';')
            for command in sql_commands:
                if command.strip():
                    cursor.execute(command)
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == "__main__":
    init_db()

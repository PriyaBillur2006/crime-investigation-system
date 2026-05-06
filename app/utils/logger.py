from app.db import get_db_connection, get_cursor

def log_activity(user_id, action, ip_address='127.0.0.1'):
    try:
        conn = get_db_connection()
        cursor = get_cursor(conn, dictionary=False)
        cursor.execute(
            'INSERT INTO activity_logs (user_id, action, ip_address) VALUES (%s, %s, %s)',
            (user_id, action, ip_address)
        )
        conn.commit()
    except Exception as e:
        print(f"Failed to log activity: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

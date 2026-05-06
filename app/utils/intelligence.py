from app.db import get_db_connection, get_cursor

def calculate_suspicion_score(title, description, location, user_id=None, ip_address=None, has_image=False):
    """
    Calculates a 'Fake Score' (0-100) based on heuristics.
    High score = High probability of being fake/suspicious.
    """
    score = 0
    
    # 1. Short Description Penalty
    if len(description) < 20:
        score += 30
    elif len(description) < 50:
        score += 15
        
    # 2. Lack of Evidence
    if not has_image:
        score += 10
        
    # 3. Duplicate Detection (Same title and location recently)
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Check for identical reports in the last 6 hours
    cursor.execute('''
        SELECT COUNT(*) as count FROM complaints 
        WHERE title = %s AND location = %s 
        AND created_at > datetime('now', '-6 hours')
    ''', (title, location))
    
    duplicates = cursor.fetchone()['count']
    if duplicates > 0:
        score += 40
        
    # 4. Spam check (Same IP or User ID recently)
    if user_id:
        cursor.execute("SELECT COUNT(*) as count FROM complaints WHERE user_id = %s AND created_at > datetime('now', '-1 hour')", (user_id,))
        recent_count = cursor.fetchone()['count']
        if recent_count > 2:
            score += 20
            
    cursor.close()
    conn.close()
    
    return min(score, 100)

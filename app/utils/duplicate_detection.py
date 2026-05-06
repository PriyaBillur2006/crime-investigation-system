from difflib import SequenceMatcher
from app.db import get_db_connection, get_cursor

def similarity_ratio(a, b):
    """Calculate similarity ratio between two strings (0-1)"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def detect_duplicate_complaints(title, description, location, category_id, threshold=0.7):
    """
    Detect potential duplicate complaints
    
    Args:
        title: Complaint title
        description: Complaint description
        location: Complaint location
        category_id: Category ID
        threshold: Similarity threshold (0-1)
    
    Returns:
        List of similar complaints with similarity scores
    """
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Get all complaints from same category
    cursor.execute('''
        SELECT id, title, description, location, created_at, status
        FROM complaints
        WHERE category_id = %s AND status != 'Rejected'
        ORDER BY created_at DESC
    ''', (category_id,))
    
    similar_complaints = []
    existing_complaints = cursor.fetchall()
    cursor.close()
    conn.close()
    
    for complaint in existing_complaints:
        # Calculate similarity scores
        title_similarity = similarity_ratio(title, complaint['title'])
        location_similarity = similarity_ratio(location or '', complaint['location'] or '')
        
        # Weighted average (title and location are more important)
        overall_similarity = (title_similarity * 0.5 + location_similarity * 0.3)
        
        # If similarity meets threshold, add to results
        if overall_similarity >= threshold:
            similar_complaints.append({
                'complaint_id': complaint['id'],
                'title': complaint['title'],
                'location': complaint['location'],
                'status': complaint['status'],
                'created_at': complaint['created_at'],
                'similarity_score': round(overall_similarity * 100, 2)
            })
    
    return similar_complaints

def check_exact_duplicate(title, location, user_id, time_window_minutes=30):
    """
    Check for exact duplicates within a time window
    
    Args:
        title: Complaint title
        location: Complaint location
        user_id: User ID
        time_window_minutes: Time window to check (default 30 minutes)
    
    Returns:
        Duplicate complaint if found, else None
    """
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    cursor.execute('''
        SELECT id, title, location, created_at
        FROM complaints
        WHERE user_id = %s 
        AND title = %s 
        AND location = %s
        AND created_at > datetime('now', '-' || ? || ' minutes')
        ORDER BY created_at DESC
        LIMIT 1
    ''', (user_id, title, location, time_window_minutes))
    
    duplicate = cursor.fetchone()
    cursor.close()
    conn.close()
    
    return duplicate

def get_duplicate_statistics(complaint_id):
    """
    Get statistics on duplicate complaints for a given complaint
    
    Returns:
        Dictionary with duplicate count and details
    """
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Get the reference complaint
    cursor.execute('''
        SELECT id, title, description, location, category_id, created_at
        FROM complaints
        WHERE id = %s
    ''', (complaint_id,))
    
    reference = cursor.fetchone()
    
    if not reference:
        cursor.close()
        conn.close()
        return None
    
    # Get similar complaints
    similar = detect_duplicate_complaints(
        reference['title'],
        reference['description'],
        reference['location'],
        reference['category_id'],
        threshold=0.65
    )
    
    # Filter out the reference complaint itself
    similar = [c for c in similar if c['complaint_id'] != complaint_id]
    
    cursor.close()
    conn.close()
    
    return {
        'reference_id': complaint_id,
        'duplicate_count': len(similar),
        'similar_complaints': similar
    }

def mark_as_duplicate(original_complaint_id, duplicate_complaint_id):
    """
    Mark a complaint as duplicate of another
    This helps in analytics and prevents duplicate investigations
    """
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    
    try:
        # Add a comment or update status noting it's a duplicate
        cursor.execute('''
            INSERT INTO case_updates (complaint_id, update_text, updated_by, is_internal)
            VALUES (%s, %s, %s, %s)
        ''', (duplicate_complaint_id, f'Marked as duplicate of complaint #{original_complaint_id}', 1, True))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        conn.rollback()
        cursor.close()
        conn.close()
        print(f"Error marking duplicate: {str(e)}")
        return False

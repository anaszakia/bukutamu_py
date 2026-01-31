from database import Database
from datetime import datetime

class Guest:
    def __init__(self):
        self.db = Database()
    
    def create(self, name, email, phone, address, face_encoding, photo_path):
        """Create a new guest"""
        query = """
        INSERT INTO guests (name, email, phone, address, face_encoding, photo_path)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        params = (name, email, phone, address, face_encoding, photo_path)
        guest_id = self.db.execute_query(query, params)
        return guest_id
    
    def get_by_id(self, guest_id):
        """Get guest by ID"""
        query = "SELECT * FROM guests WHERE id = %s"
        result = self.db.execute_query(query, (guest_id,))
        return result[0] if result else None
    
    def get_all(self):
        """Get all guests"""
        query = "SELECT * FROM guests ORDER BY created_at DESC"
        return self.db.execute_query(query)
    
    def get_all_face_encodings(self):
        """Get all face encodings with guest IDs"""
        query = "SELECT id, name, face_encoding FROM guests"
        return self.db.execute_query(query)
    
    def update(self, guest_id, name=None, email=None, phone=None, address=None):
        """Update guest information"""
        updates = []
        params = []
        
        if name:
            updates.append("name = %s")
            params.append(name)
        if email:
            updates.append("email = %s")
            params.append(email)
        if phone:
            updates.append("phone = %s")
            params.append(phone)
        if address:
            updates.append("address = %s")
            params.append(address)
        
        if not updates:
            return False
        
        params.append(guest_id)
        query = f"UPDATE guests SET {', '.join(updates)} WHERE id = %s"
        self.db.execute_query(query, tuple(params))
        return True
    
    def delete(self, guest_id):
        """Delete a guest"""
        query = "DELETE FROM guests WHERE id = %s"
        self.db.execute_query(query, (guest_id,))
        return True
    
    def search(self, keyword):
        """Search guests by name, email, or phone"""
        query = """
        SELECT * FROM guests 
        WHERE name LIKE %s OR email LIKE %s OR phone LIKE %s
        ORDER BY created_at DESC
        """
        search_term = f"%{keyword}%"
        return self.db.execute_query(query, (search_term, search_term, search_term))


class Visit:
    def __init__(self):
        self.db = Database()
    
    def create(self, guest_id, notes=None):
        """Record a new visit"""
        query = """
        INSERT INTO visits (guest_id, notes)
        VALUES (%s, %s)
        """
        visit_id = self.db.execute_query(query, (guest_id, notes))
        return visit_id
    
    def get_by_guest_id(self, guest_id):
        """Get all visits for a specific guest"""
        query = """
        SELECT v.*, g.name as guest_name
        FROM visits v
        JOIN guests g ON v.guest_id = g.id
        WHERE v.guest_id = %s
        ORDER BY v.visit_date DESC
        """
        return self.db.execute_query(query, (guest_id,))
    
    def get_all(self, limit=100):
        """Get all visits"""
        query = """
        SELECT v.*, g.name as guest_name, g.email, g.phone
        FROM visits v
        JOIN guests g ON v.guest_id = g.id
        ORDER BY v.visit_date DESC
        LIMIT %s
        """
        return self.db.execute_query(query, (limit,))
    
    def get_recent_visits(self, days=7):
        """Get visits from the last N days"""
        query = """
        SELECT v.*, g.name as guest_name, g.email, g.phone
        FROM visits v
        JOIN guests g ON v.guest_id = g.id
        WHERE v.visit_date >= DATE_SUB(NOW(), INTERVAL %s DAY)
        ORDER BY v.visit_date DESC
        """
        return self.db.execute_query(query, (days,))

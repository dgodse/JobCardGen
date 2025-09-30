import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from models import JobCard
import os

DATABASE_PATH = "job_cards.db"

def get_connection():
    """Get database connection"""
    return sqlite3.connect(DATABASE_PATH)

def init_database():
    """Initialize the database with required tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Create job_cards table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                wo_number TEXT UNIQUE NOT NULL,
                date TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                contact_person TEXT,
                contact_no TEXT,
                job_name TEXT NOT NULL,
                final_qty INTEGER,
                gsm TEXT,
                paper_type TEXT,
                paper_size TEXT,
                final_cut_size TEXT,
                paper_required INTEGER,
                westage TEXT,
                no_of_colours INTEGER,
                impression TEXT,
                sample_given TEXT,
                date_of_delivery TEXT,
                punch BOOLEAN,
                punching BOOLEAN,
                positive_tracing BOOLEAN,
                plate TEXT,
                lamination BOOLEAN,
                binding TEXT,
                gripper_palti BOOLEAN,
                side_palti BOOLEAN,
                single_side BOOLEAN,
                front_back BOOLEAN,
                remarks TEXT,
                job_details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        print("Database initialized successfully")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        conn.rollback()
    finally:
        conn.close()

def get_next_wo_number() -> str:
    """Get the next available W.O. number in format YYYY/MMM/N"""
    from datetime import datetime
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        current_date = datetime.now()
        year = current_date.year
        month = current_date.strftime('%b')
        prefix = f"{year}/{month}/"
        
        # Get all W.O. numbers for current month and find max number
        cursor.execute(
            "SELECT wo_number FROM job_cards WHERE wo_number LIKE ?",
            (f"{prefix}%",)
        )
        results = cursor.fetchall()
        
        if results:
            # Extract numbers and find maximum
            numbers = []
            for (wo,) in results:
                try:
                    num = int(wo.split('/')[-1])
                    numbers.append(num)
                except (ValueError, IndexError):
                    continue
            
            next_number = max(numbers) + 1 if numbers else 1
        else:
            # First entry for this month
            next_number = 1
        
        return f"{prefix}{next_number}"
        
    except Exception as e:
        print(f"Error getting next W.O. number: {e}")
        return f"{datetime.now().year}/{datetime.now().strftime('%b')}/1"
    finally:
        conn.close()

def save_job_card(job_card: JobCard) -> bool:
    """Save a job card to the database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Convert job card to dictionary
        data = job_card.to_dict()
        
        # Prepare the SQL statement
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        
        sql = f"INSERT INTO job_cards ({columns}) VALUES ({placeholders})"
        cursor.execute(sql, list(data.values()))
        
        conn.commit()
        print(f"Job card {job_card.wo_number} saved successfully")
        return True
        
    except sqlite3.IntegrityError as e:
        print(f"Error: W.O. number {job_card.wo_number} already exists")
        conn.rollback()
        return False
    except Exception as e:
        print(f"Error saving job card: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_job_cards() -> List[Dict[str, Any]]:
    """Get all job cards from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT wo_number, date, customer_name, contact_person, contact_no,
                   job_name, final_qty, gsm, paper_type, paper_size, final_cut_size,
                   paper_required, westage, no_of_colours, impression, sample_given,
                   date_of_delivery, punch, punching, positive_tracing, plate,
                   lamination, binding, gripper_palti, side_palti, single_side,
                   front_back, remarks, job_details
            FROM job_cards ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        job_cards = []
        for row in rows:
            job_card_dict = dict(zip(columns, row))
            
            # Parse job_details JSON
            if job_card_dict['job_details']:
                try:
                    job_card_dict['job_details'] = json.loads(job_card_dict['job_details'])
                except json.JSONDecodeError:
                    job_card_dict['job_details'] = []
            else:
                job_card_dict['job_details'] = []
            
            job_cards.append(job_card_dict)
        
        return job_cards
        
    except Exception as e:
        print(f"Error retrieving job cards: {e}")
        return []
    finally:
        conn.close()

def get_job_card_by_wo(wo_number: str) -> Optional[Dict[str, Any]]:
    """Get a specific job card by W.O. number"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT wo_number, date, customer_name, contact_person, contact_no,
                   job_name, final_qty, gsm, paper_type, paper_size, final_cut_size,
                   paper_required, westage, no_of_colours, impression, sample_given,
                   date_of_delivery, punch, punching, positive_tracing, plate,
                   lamination, binding, gripper_palti, side_palti, single_side,
                   front_back, remarks, job_details
            FROM job_cards WHERE wo_number = ?
        ''', (wo_number,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        columns = [description[0] for description in cursor.description]
        job_card_dict = dict(zip(columns, row))
        
        # Parse job_details JSON
        if job_card_dict['job_details']:
            try:
                job_card_dict['job_details'] = json.loads(job_card_dict['job_details'])
            except json.JSONDecodeError:
                job_card_dict['job_details'] = []
        else:
            job_card_dict['job_details'] = []
        
        return job_card_dict
        
    except Exception as e:
        print(f"Error retrieving job card {wo_number}: {e}")
        return None
    finally:
        conn.close()

def delete_job_card(wo_number: int) -> bool:
    """Delete a job card by W.O. number"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM job_cards WHERE wo_number = ?', (wo_number,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"Job card {wo_number} deleted successfully")
            return True
        else:
            print(f"Job card {wo_number} not found")
            return False
            
    except Exception as e:
        print(f"Error deleting job card {wo_number}: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def update_job_card(job_card: JobCard) -> bool:
    """Update an existing job card"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Convert job card to dictionary
        data = job_card.to_dict()
        wo_number = data.pop('wo_number')  # Remove wo_number from data for SET clause
        
        # Prepare the SQL statement
        set_clause = ', '.join([f"{key} = ?" for key in data.keys()])
        sql = f"UPDATE job_cards SET {set_clause} WHERE wo_number = ?"
        
        cursor.execute(sql, list(data.values()) + [wo_number])
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"Job card {wo_number} updated successfully")
            return True
        else:
            print(f"Job card {wo_number} not found")
            return False
            
    except Exception as e:
        print(f"Error updating job card: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def search_job_cards(search_term: str, search_field: str = 'customer_name') -> List[Dict[str, Any]]:
    """Search job cards by specific field"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        valid_fields = ['customer_name', 'job_name', 'contact_person', 'contact_no']
        if search_field not in valid_fields:
            search_field = 'customer_name'
        
        sql = f'''
            SELECT wo_number, date, customer_name, contact_person, contact_no,
                   job_name, final_qty, gsm, paper_type, paper_size, final_cut_size,
                   paper_required, westage, no_of_colours, impression, sample_given,
                   date_of_delivery, punch, punching, positive_tracing, plate,
                   lamination, binding, gripper_palti, side_palti, single_side,
                   front_back, remarks, job_details
            FROM job_cards 
            WHERE {search_field} LIKE ?
            ORDER BY wo_number DESC
        '''
        
        cursor.execute(sql, (f'%{search_term}%',))
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        job_cards = []
        for row in rows:
            job_card_dict = dict(zip(columns, row))
            
            # Parse job_details JSON
            if job_card_dict['job_details']:
                try:
                    job_card_dict['job_details'] = json.loads(job_card_dict['job_details'])
                except json.JSONDecodeError:
                    job_card_dict['job_details'] = []
            else:
                job_card_dict['job_details'] = []
            
            job_cards.append(job_card_dict)
        
        return job_cards
        
    except Exception as e:
        print(f"Error searching job cards: {e}")
        return []
    finally:
        conn.close()

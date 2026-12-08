import sqlite3
from datetime import datetime

# This module handles database creation and resource storage
# Used for storing user sessions and placement resources

class DatabaseManager:
    def __init__(self, db_path="placement_resources.db"):
        self.db_path = db_path
        self.create_tables()
    
    def create_tables(self):
        # Initialize all required tables for the system
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Store user session and goals
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                session_id TEXT PRIMARY KEY,
                user_name TEXT,
                created_at TEXT,
                last_updated TEXT
            )
        ''')
        
        # Store user goals and preferences
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_goals (
                goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                goal_text TEXT,
                role_preference TEXT,
                skill_category TEXT,
                created_at TEXT,
                FOREIGN KEY(session_id) REFERENCES user_sessions(session_id)
            )
        ''')
        
        # Store conversation history (memory component - L5)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                user_input TEXT,
                assistant_response TEXT,
                timestamp TEXT,
                turn_number INTEGER,
                FOREIGN KEY(session_id) REFERENCES user_sessions(session_id)
            )
        ''')
        
        # Store placement resources for retrieval (retrieval component - L6)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS resources (
                resource_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                description TEXT,
                role_category TEXT,
                skill_tags TEXT,
                difficulty_level TEXT,
                content TEXT,
                resource_type TEXT,
                created_at TEXT
            )
        ''')
        
        # Store search history for user tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                search_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                search_query TEXT,
                results_count INTEGER,
                timestamp TEXT,
                FOREIGN KEY(session_id) REFERENCES user_sessions(session_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user_session(self, session_id, user_name):
        # Create new user session
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO user_sessions (session_id, user_name, created_at, last_updated)
            VALUES (?, ?, ?, ?)
        ''', (session_id, user_name, current_time, current_time))
        
        conn.commit()
        conn.close()
    
    def add_resource(self, title, description, role_category, skill_tags, 
                    difficulty_level, content, resource_type):
        # Add a new resource to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO resources 
            (title, description, role_category, skill_tags, difficulty_level, content, resource_type, created_at)
            SELECT ?, ?, ?, ?, ?, ?, ?, ?
            WHERE NOT EXISTS (SELECT 1 FROM resources WHERE title = ?)
        ''', (title, description, role_category, skill_tags, difficulty_level, content, resource_type, current_time, title))
        
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        
        return last_id
    
    def save_user_goal(self, session_id, goal_text, role_preference, skill_category):
        # Store user goals for memory component (L5)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO user_goals (session_id, goal_text, role_preference, skill_category, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, goal_text, role_preference, skill_category, current_time))
        
        conn.commit()
        conn.close()
    
    def get_user_goals(self, session_id):
        # Retrieve user's stored goals (memory - L5)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT goal_text, role_preference, skill_category FROM user_goals
            WHERE session_id = ?
            ORDER BY created_at DESC
        ''', (session_id,))
        
        goals = cursor.fetchall()
        conn.close()
        
        return goals
    
    def save_conversation_turn(self, session_id, user_input, assistant_response, turn_number):
        # Save conversation history (memory component - L5)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO conversation_history 
            (session_id, user_input, assistant_response, timestamp, turn_number)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, user_input, assistant_response, current_time, turn_number))
        
        conn.commit()
        conn.close()
    
    def get_conversation_history(self, session_id, last_n_turns=5):
        # Get previous conversation turns for context (memory - L5)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_input, assistant_response FROM conversation_history
            WHERE session_id = ?
            ORDER BY turn_number DESC
            LIMIT ?
        ''', (session_id, last_n_turns))
        
        history = cursor.fetchall()
        conn.close()
        
        # Return in chronological order
        return list(reversed(history))
    
    def get_all_resources(self):
        # Get all resources for indexing
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT resource_id, title, description, role_category, skill_tags, content
            FROM resources
            WHERE resource_id IN (SELECT MIN(resource_id) FROM resources GROUP BY title)
            ORDER BY resource_id
        ''')
        
        resources = cursor.fetchall()
        conn.close()
        
        return resources
    
    def search_resources_by_role(self, role_category):
        # Search resources by role category (retrieval - L6)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT resource_id, title, description, difficulty_level
            FROM resources
            WHERE role_category LIKE ?
              AND resource_id IN (SELECT MIN(resource_id) FROM resources GROUP BY title)
            ORDER BY resource_id
        ''', (f'%{role_category}%',))
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def save_search_query(self, session_id, search_query, results_count):
        # Track user searches for memory component
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO search_history (session_id, search_query, results_count, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (session_id, search_query, results_count, current_time))
        
        conn.commit()
        conn.close()
    
    def get_search_history(self, session_id):
        # Get user's previous searches
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT search_query FROM search_history
            WHERE session_id = ?
            ORDER BY timestamp DESC
            LIMIT 5
        ''', (session_id,))
        
        searches = cursor.fetchall()
        conn.close()
        
        return [s[0] for s in searches]

import sqlite3
from datetime import datetime

# This module implements memory management (L5 capability)
# It tracks user context, goals, and conversation state

class MemoryManager:
    def __init__(self, db_path="placement_resources.db"):
        self.db_path = db_path
        self.current_session_id = None
        self.conversation_turns = 0
    
    def initialize_session(self, session_id, user_name):
        # Start new session for user
        self.current_session_id = session_id
        self.conversation_turns = 0
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_sessions (session_id, user_name, created_at, last_updated)
            VALUES (?, ?, ?, ?)
        ''', (session_id, user_name, current_time, current_time))
        
        conn.commit()
        conn.close()
        
        return f"Session started for {user_name}. I'll remember your goals and preferences."
    
    def add_goal_to_memory(self, goal_text, role_preference="", skill_category=""):
        # Store user's placement goals in memory (L5)
        if not self.current_session_id:
            return "Error: No active session"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO user_goals (session_id, goal_text, role_preference, skill_category, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (self.current_session_id, goal_text, role_preference, skill_category, current_time))
        
        conn.commit()
        conn.close()
        
        return f"Goal recorded: {goal_text}"
    
    def retrieve_user_goals(self):
        # Get stored goals from memory (L5)
        if not self.current_session_id:
            return []
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT goal_text, role_preference, skill_category FROM user_goals
            WHERE session_id = ?
            ORDER BY goal_id DESC
        ''', (self.current_session_id,))
        
        goals = cursor.fetchall()
        conn.close()
        
        return goals
    
    def save_conversation_turn(self, user_input, assistant_response):
        # Store conversation for context retention (L5)
        if not self.current_session_id:
            return
        
        self.conversation_turns += 1
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO conversation_history 
            (session_id, user_input, assistant_response, timestamp, turn_number)
            VALUES (?, ?, ?, ?, ?)
        ''', (self.current_session_id, user_input, assistant_response, current_time, self.conversation_turns))
        
        conn.commit()
        conn.close()
    
    def get_conversation_context(self, num_turns=3):
        # Retrieve previous conversation for context (L5)
        if not self.current_session_id:
            return ""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_input, assistant_response FROM conversation_history
            WHERE session_id = ?
            ORDER BY turn_number DESC
            LIMIT ?
        ''', (self.current_session_id, num_turns))
        
        history = cursor.fetchall()
        conn.close()
        
        # Reverse to get chronological order
        history = list(reversed(history))
        
        context_text = ""
        for user_input, assistant_response in history:
            context_text += f"User: {user_input}\nAssistant: {assistant_response}\n"
        
        return context_text
    
    def get_user_preferences(self):
        # Get user's role and skill preferences from goals
        goals = self.retrieve_user_goals()
        
        preferences = {
            'roles': set(),
            'skills': set()
        }
        
        for goal_text, role_pref, skill_cat in goals:
            if role_pref:
                preferences['roles'].add(role_pref)
            if skill_cat:
                preferences['skills'].add(skill_cat)
        
        return preferences
    
    def build_context_string(self):
        # Create a context string for the current user state
        goals = self.retrieve_user_goals()
        prefs = self.get_user_preferences()
        
        context = "User Context:\n"
        
        if goals:
            context += "Goals: "
            goal_texts = [g[0] for g in goals]
            context += ", ".join(goal_texts) + "\n"
        
        if prefs['roles']:
            context += "Role Interests: "
            context += ", ".join(list(prefs['roles'])[:3]) + "\n"
        
        if prefs['skills']:
            context += "Skill Focus: "
            context += ", ".join(list(prefs['skills'])[:3]) + "\n"
        
        return context
    
    def clear_session(self):
        # End session but keep conversation history
        self.current_session_id = None
        self.conversation_turns = 0
        return "Session ended. Data saved."

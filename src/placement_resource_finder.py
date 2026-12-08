"""Conversation routing for placement preparation (L1–L3, L5 and L6)."""

import re
import uuid

from src.database_setup import DatabaseManager
from src.memory_manager import MemoryManager
from src.semantic_retriever import SemanticRetriever


class PlacementResourceFinder:
    QUIT_COMMANDS = {"quit", "exit", "bye", "goodbye"}
    HELP_COMMANDS = {"help", "what can you do"}
    RECALL = re.compile(
        r"^(?:what (?:was|were|is|are) my (?:earlier |previous |saved )?goals?\b"
        r"|what (?:did i tell you|do you remember)\b"
        r"|(?:do you|can you) remember\b|recall my goals?\b)"
    )
    GOAL = re.compile(
        r"^(?:my goal (?:is|was)|i (?:want to|aim to|need to (?:improve|practice))"
        r"|(?:i am|i['’]m) (?:preparing for|looking to))\b"
    )
    PERSONAL = {
        "any tips", "what should i study next", "recommend something for me",
        "recommend resources for me", "what resources do you recommend for me",
        "what resources do you recommend", "show me resources for my goal",
        "what resources would you recommend", "what resources would you recommend for me",
        "what resources can you recommend", "what resources can you recommend for me",
    }
    ROLES = {
        "Software Engineer": r"software engineer|swe",
        "Machine Learning Engineer": r"machine learning engineer|ml engineer",
        "Data Scientist": r"data scientist",
        "Product Manager": r"product manager|product management",
        "Frontend Developer": r"frontend|front.end",
        "Backend Developer": r"backend|back.end",
        "Data Analyst": r"data analyst|data analytics",
    }
    SKILLS = {
        "Python": r"python", "Java": r"java", "JavaScript": r"javascript",
        "SQL": r"sql", "Machine Learning": r"machine learning|deep learning|ml",
        "Data Structures and Algorithms": r"data structures|algorithms|dsa",
        "Quantitative Aptitude": r"aptitude|logical reasoning",
    }

    def __init__(self, db_path="placement_resources.db", retriever=None):
        self.db = DatabaseManager(db_path)
        self.memory = MemoryManager(db_path)
        self.retriever = retriever if retriever is not None else SemanticRetriever()
        self.user_session = None
        self.index_built = False

    def initialize_system(self):
        if self.index_built:
            return
        self._populate_sample_resources()
        self.retriever.build_index(self.db.get_all_resources())
        self.index_built = True

    def _populate_sample_resources(self):
        # Add sample resources to database
        resources = [
            {
                'title': 'Technical Interview Preparation Guide',
                'description': 'Complete guide covering data structures, algorithms, and coding problems',
                'role_category': 'Software Engineer, Development',
                'skill_tags': 'DSA, Coding, Algorithms',
                'difficulty': 'Intermediate',
                'content': 'Learn essential data structures like arrays, linked lists, trees, and graphs. Practice coding problems from online judges.'
            },
            {
                'title': 'Behavioral Interview Tips',
                'description': 'Master the STAR method and answer common behavioral questions effectively',
                'role_category': 'All Roles, HR',
                'skill_tags': 'Communication, Soft Skills',
                'difficulty': 'Beginner',
                'content': 'Use STAR method (Situation, Task, Action, Result) to structure your answers. Practice common questions like conflict resolution.'
            },
            {
                'title': 'SQL and Database Interview Questions',
                'description': 'Comprehensive SQL query practice and database design concepts',
                'role_category': 'Database Administrator, Backend Developer',
                'skill_tags': 'Database, SQL, Query Optimization',
                'difficulty': 'Intermediate',
                'content': 'Master JOIN operations, subqueries, indexing, and optimization. Practice on actual databases.'
            },
            {
                'title': 'Product Management Interview Guide',
                'description': 'Learn about product thinking, case studies, and market analysis',
                'role_category': 'Product Manager, Analyst',
                'skill_tags': 'Product Thinking, Strategy, Analytics',
                'difficulty': 'Advanced',
                'content': 'Understand market sizing, feature prioritization, and user-centric design. Practice product case interviews.'
            },
            {
                'title': 'Python Programming Problems',
                'description': 'Medium to hard level Python coding problems with solutions',
                'role_category': 'Python Developer, Software Engineer',
                'skill_tags': 'Python, Coding, Problem Solving',
                'difficulty': 'Intermediate',
                'content': 'Practice problems covering Python-specific concepts, decorators, generators, and optimization techniques.'
            },
            {
                'title': 'Machine Learning Interview Preparation',
                'description': 'ML concepts, algorithms, and practical implementation questions',
                'role_category': 'Machine Learning Engineer, Data Scientist',
                'skill_tags': 'ML, Deep Learning, Statistics',
                'difficulty': 'Advanced',
                'content': 'Study supervised and unsupervised learning, neural networks, feature engineering, and model evaluation.'
            },
            {
                'title': 'System Design Interview Guide',
                'description': 'Learn to design large-scale distributed systems',
                'role_category': 'Senior Developer, Architect',
                'skill_tags': 'System Design, Architecture, Scalability',
                'difficulty': 'Advanced',
                'content': 'Practice designing systems like Twitter, YouTube, and ride-sharing apps. Focus on scalability and reliability.'
            },
            {
                'title': 'Resume Writing Guide for Tech',
                'description': 'Tips to highlight your technical skills and projects on resume',
                'role_category': 'All Roles',
                'skill_tags': 'Resume, Job Application',
                'difficulty': 'Beginner',
                'content': 'Use action verbs, quantify achievements, and highlight relevant projects. Keep it to one page.'
            },
            {
                'title': 'Data Analysis Interview Questions',
                'description': 'SQL, statistics, and analytics problem solving',
                'role_category': 'Data Analyst, Analytics Engineer',
                'skill_tags': 'SQL, Statistics, Analytics',
                'difficulty': 'Intermediate',
                'content': 'Practice data manipulation, statistical analysis, and business problem solving with datasets.'
            },
            {
                'title': 'Frontend Development Interview Topics',
                'description': 'HTML, CSS, JavaScript, and framework-specific interview questions',
                'role_category': 'Frontend Developer, Web Developer',
                'skill_tags': 'JavaScript, React, Web Development',
                'difficulty': 'Intermediate',
                'content': 'Master DOM manipulation, async JavaScript, React hooks, and CSS layouts. Build projects to showcase.'
            },
            {
                'title': 'Quantitative Aptitude Practice',
                'description': 'Aptitude questions on percentages, ratios, and logical reasoning for campus placement',
                'role_category': 'All Roles',
                'skill_tags': 'Aptitude, Percentages, Ratios, Logical Reasoning',
                'difficulty': 'Beginner',
                'content': 'A practice score rises from 40 to 50. The percentage increase is (50 - 40) / 40 × 100 = 25%. Try the same method for a drop from 80 to 60.'
            }
        ]
        
        for res in resources:
            self.db.add_resource(
                title=res['title'],
                description=res['description'],
                role_category=res['role_category'],
                skill_tags=res['skill_tags'],
                difficulty_level=res['difficulty'],
                content=res['content'],
                resource_type='Learning Material'
            )
        

    def start_session(self, user_name="Student"):
        self.user_session = uuid.uuid4().hex
        self.memory.initialize_session(self.user_session, user_name)
        return (
            f"Welcome to Placement Preparation Resource Finder, {user_name}!\n"
            "State a career goal or search for aptitude and interview resources. "
            "Type 'help' for examples or 'quit' to end the session."
        )

    def process_input(self, user_input):
        if not self.user_session:
            return "Start a session first."
        if not isinstance(user_input, str) or not user_input.strip():
            return "Please enter a placement goal or a resource question."
        value = user_input.strip()
        intent_text = " ".join(value.casefold().split()).rstrip("?!.")

        if intent_text in self.QUIT_COMMANDS:
            self.user_session = None
            return self.memory.clear_session()
        if len(value) > 500:
            return "Please keep your question to 500 characters or fewer."
        if intent_text in self.HELP_COMMANDS:
            response = (
                "Try 'I want to become a backend developer and practice SQL', "
                "'What was my earlier goal?', 'What resources do you recommend for me?', "
                "or 'Show me quantitative aptitude practice'."
            )
        elif self.RECALL.match(intent_text):
            response = self._handle_memory_query()
        elif self.GOAL.match(intent_text):
            response = self._handle_goal_input(value)
        elif intent_text in self.PERSONAL:
            goals = self.memory.retrieve_user_goals()
            if goals:
                goal, role, skill = goals[0]
                query = " ".join(part for part in (role, skill) if part) or goal
                response = self._handle_search_query(value, query, goal)
            else:
                response = "Tell me your placement goal or name a role or skill to search for."
        else:
            response = self._handle_search_query(value, value)

        self.memory.save_conversation_turn(value, response)
        return response

    def _handle_goal_input(self, user_input):
        text = user_input.casefold()
        role = next((label for label, pattern in self.ROLES.items()
                     if re.search(rf"\b(?:{pattern})\b", text)), "")
        skill = next((label for label, pattern in self.SKILLS.items()
                      if re.search(rf"\b(?:{pattern})\b", text)), "")
        self.memory.add_goal_to_memory(user_input, role, skill)
        response = [f"Goal saved: {user_input}"]
        if role:
            response.append(f"Role: {role}")
        if skill:
            response.append(f"Skill: {skill}")
        response.append("Ask what resources I recommend to use this goal.")
        return "\n".join(response)

    def _handle_search_query(self, user_input, query, goal=None):
        if not self.index_built:
            return "Resource search is unavailable until the index is built."
        try:
            results = self.retriever.search_resources(query)
        except RuntimeError:
            return "Resource search is unavailable. Please try again."

        self.db.save_search_query(self.user_session, user_input, len(results))
        if not results:
            return "No relevant placement resources were found. Try a specific role or skill."

        heading = f"Found {len(results)} matching resource(s)."
        if goal:
            heading += f" Using saved goal: {goal}"
        rows = [
            f"{i}. {result['title']} (similarity {result['similarity_score']:.3f})\n"
            f"   {result['content']}"
            for i, result in enumerate(results, 1)
        ]
        return "\n".join([heading, *rows])

    def _handle_memory_query(self):
        goals = self.memory.retrieve_user_goals()
        if not goals:
            return "No goals recorded in this session."
        return "Goals saved in this session:\n" + "\n".join(
            f"- {goal}" for goal, _, _ in goals
        )

    def run_interactive(self):
        self.initialize_system()
        print(self.start_session())
        while self.user_session:
            try:
                user_input = input("\nYou: ")
            except (EOFError, KeyboardInterrupt):
                print(f"\n{self.process_input('quit')}")
                break
            print(f"Assistant: {self.process_input(user_input)}")

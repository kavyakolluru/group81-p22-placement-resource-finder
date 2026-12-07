"""Streamlit web interface for P22 Placement Preparation Resource Finder."""

from html import escape

import streamlit as st

from src.placement_resource_finder import PlacementResourceFinder

# Page configuration
st.set_page_config(
    page_title="P22 Placement Preparation Resource Finder",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .stChatMessage {
        font-size: 0.95rem;
    }
    .goal-card {
        border-left: 4px solid #4CAF50;
        padding: 15px;
        margin: 10px 0;
        background-color: #f1f8f4;
        border-radius: 4px;
    }
    </style>
""", unsafe_allow_html=True)

def start_new_session():
    st.session_state.placement_finder.start_session("Student")
    st.session_state.chat_history = []
    st.session_state.current_goal = None
    st.session_state.user_input = ""


def submit_message(message=None):
    if message is None:
        message = st.session_state.user_input
        st.session_state.user_input = ""
    if not message.strip():
        return

    finder = st.session_state.placement_finder
    response = finder.process_input(message)
    st.session_state.chat_history.extend([
        {"role": "user", "content": message},
        {"role": "assistant", "content": response},
    ])
    if not finder.user_session:
        st.session_state.current_goal = None
    elif response.startswith("Goal saved: "):
        st.session_state.current_goal = response.splitlines()[0].removeprefix("Goal saved: ")


def clear_chat():
    st.session_state.chat_history = []


if "placement_finder" not in st.session_state:
    st.session_state.placement_finder = PlacementResourceFinder()
    st.session_state.placement_finder.initialize_system()
    start_new_session()

session_active = bool(st.session_state.placement_finder.user_session)

with st.sidebar:
    st.title("🎓 P22 Resource Finder")
    st.markdown("---")
    st.subheader("Quick Actions")

    st.button("Start New Session", use_container_width=True, on_click=start_new_session)
    st.button("🔄 Recall My Goals", use_container_width=True, disabled=not session_active,
              on_click=submit_message, args=("What was my goal?",))
    st.button("📚 Browse Resources", use_container_width=True, disabled=not session_active,
              on_click=submit_message, args=("Show me interview and aptitude resources",))
    st.button("❓ Get Help", use_container_width=True, disabled=not session_active,
              on_click=submit_message, args=("help",))
    st.button("🗑️ Clear Chat", use_container_width=True, on_click=clear_chat)

    st.markdown("---")
    st.subheader("About This Tool")
    st.markdown("""
    **P22: Placement Preparation Resource Finder**
    
    This AI-powered tool helps you:
    - 🎯 Set and remember career goals
    - 📖 Find relevant preparation resources
    - 🔍 Search by role or skill
    - 💬 Have multi-turn conversations
    
    **Technologies:**
    - L5: SQLite Memory
    - L6: FAISS Semantic Search
    - L1-L3: Conversation Workflow
    
    """)
    st.caption("Session active" if session_active else "Session ended")

# Main content area
st.title("🎓 Placement Preparation Resource Finder")
st.markdown("### Your AI-Powered Career Preparation Assistant")

# Display current goal if set
if st.session_state.current_goal:
    with st.container():
        st.markdown(f"""
        <div class="goal-card">
        <strong>📌 Your Current Goal:</strong><br>
        {escape(st.session_state.current_goal)}
        </div>
        """, unsafe_allow_html=True)

# Chat display
st.subheader("💬 Conversation")

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        content = escape(message["content"])
        st.html(f'<div style="white-space: pre-wrap; overflow-wrap: anywhere;">{content}</div>')

st.markdown("---")
st.subheader("Your Message")

if not session_active:
    st.info("This session has ended. Select Start New Session to continue.")

col1, col2 = st.columns([6, 1])
with col1:
    st.text_input(
        "Type your message here...",
        key="user_input",
        placeholder="E.g., 'I want to become a software engineer'",
        disabled=not session_active,
    )

with col2:
    st.button("Send", use_container_width=True, type="primary",
              disabled=not session_active, on_click=submit_message)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; font-size: 0.85rem;">
<p>P22 Placement Preparation Resource Finder | Group 81 | BITS Pilani WILP</p>
<p>Powered by FAISS Semantic Search + SQLite Memory Management</p>
</div>
""", unsafe_allow_html=True)

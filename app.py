import streamlit as st
from datetime import date, datetime, time
import sqlite3
from pathlib import Path

st.set_page_config(page_title="Mobasher LinkedIn Agent", page_icon="📅", layout="wide")
DB = Path(__file__).with_name("posts.db")
TOPICS = ["Primavera P6", "Project Planning", "Project Controls", "Construction Management", "Delay Analysis"]


def connect():
    return sqlite3.connect(DB)


def initialize():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            content TEXT NOT NULL,
            publish_at TEXT,
            status TEXT NOT NULL DEFAULT 'Draft',
            created_at TEXT NOT NULL
        )""")


def sample_post(topic):
    return (f"What makes {topic} effective on a construction project?\n\n"
            "Clear assumptions, realistic milestones, and regular progress reviews help "
            "planning teams identify constraints early. A schedule is most useful when "
            "it reflects actual site conditions and supports timely decisions.\n\n"
            "What practice has helped your team improve planning reliability?\n\n"
            "#ProjectPlanning #Construction #ProjectControls")


initialize()
st.title("🚀 Mobasher LinkedIn Agent")
st.caption("Beginner prototype • Local sample generation • No LinkedIn connection yet")
page = st.sidebar.radio("Navigation", ["Dashboard", "Create Post", "Manage Posts", "Settings"])

if page == "Dashboard":
    with connect() as db:
        rows = db.execute("SELECT status, COUNT(*) FROM posts GROUP BY status").fetchall()
    counts = dict(rows)
    a, b, c = st.columns(3)
    a.metric("Drafts", counts.get("Draft", 0))
    b.metric("Approved", counts.get("Approved", 0))
    c.metric("Published", counts.get("Published", 0))
    st.info("Posts are saved in this Codespace's SQLite database. They are not sent to LinkedIn.")

elif page == "Create Post":
    st.subheader("Create a LinkedIn post")
    topic = st.selectbox("Topic", TOPICS)
    if st.button("Generate sample post"):
        st.session_state.post_text = sample_post(topic)
    content = st.text_area("Edit your post", key="post_text", height=240)
    publish_date = st.date_input("Planned date", min_value=date.today())
    publish_time = st.time_input("Planned time (Saudi Arabia)", value=time(9, 0))
    if st.button("Save draft", type="primary"):
        if not content.strip():
            st.error("Write or generate a post first.")
        else:
            scheduled = datetime.combine(publish_date, publish_time).isoformat(timespec="minutes")
            with connect() as db:
                db.execute("INSERT INTO posts (topic, content, publish_at, status, created_at) VALUES (?, ?, ?, ?, ?)",
                           (topic, content.strip(), scheduled, "Draft", datetime.now().isoformat(timespec="seconds")))
            st.success("Draft saved. Open Manage Posts to approve it.")

elif page == "Manage Posts":
    st.subheader("Manage saved posts")
    with connect() as db:
        posts = db.execute("SELECT id, topic, content, publish_at, status FROM posts ORDER BY id DESC").fetchall()
    if not posts:
        st.info("No posts yet. Create your first draft.")
    for post_id, topic, content, publish_at, status in posts:
        with st.expander(f"#{post_id} • {topic} • {status} • {publish_at}"):
            st.text(content)
            if status == "Draft" and st.button("Approve", key=f"approve_{post_id}"):
                with connect() as db:
                    db.execute("UPDATE posts SET status='Approved' WHERE id=?", (post_id,))
                st.rerun()
            if st.button("Delete", key=f"delete_{post_id}"):
                with connect() as db:
                    db.execute("DELETE FROM posts WHERE id=?", (post_id,))
                st.rerun()

else:
    st.subheader("Connection status")
    st.warning("LinkedIn is not connected. Automatic posting is not enabled.")
    st.write("Next lessons: AI API integration, LinkedIn OAuth, and a reliable publishing scheduler.")
    st.write("Never paste your LinkedIn password, API keys, or client secret into source code.")

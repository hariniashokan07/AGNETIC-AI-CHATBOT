import sqlite3
from datetime import datetime


DB_NAME = "chatbot.db"


# Create conversations table
def init_db():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            thread_id TEXT PRIMARY KEY,
            title TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# Create a new conversation
def create_conversation(thread_id, title="New Chat"):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    created_at = datetime.now().isoformat()

    cursor.execute(
        """
        INSERT INTO conversations (thread_id, title, created_at)
        VALUES (?, ?, ?)
        """,
        (thread_id, title, created_at)
    )

    conn.commit()
    conn.close()


# Get all conversations
def get_conversations():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT thread_id, title, created_at
        FROM conversations
        ORDER BY created_at DESC
        """
    )

    conversations = cursor.fetchall()

    conn.close()

    return conversations


# Update conversation title
def update_title(thread_id, title):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE conversations
        SET title = ?
        WHERE thread_id = ?
        """,
        (title, thread_id)
    )

    conn.commit()
    conn.close()


# Delete a conversation
def delete_conversation(thread_id):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM conversations
        WHERE thread_id = ?
        """,
        (thread_id,)
    )

    conn.commit()
    conn.close()


# Initialize database
init_db()
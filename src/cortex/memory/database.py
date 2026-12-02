
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATABASE_DIR / "cortex.db"


class DatabaseManager:

    def __init__(self):
        DATABASE_DIR.mkdir(parents=True, exist_ok=True)
        self.initialize_database()

    def connect(self):
        return sqlite3.connect(DATABASE_PATH)

    def initialize_database(self):

        with self.connect() as connection:

            # ---------------- TASK TABLE ----------------

            connection.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    request TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    result TEXT
                )
            """)

            # ---------------- MESSAGE TABLE ----------------

            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                ON messages (conversation_id, id)
            """)

            # ---------------- CONVERSATION TABLE ----------------

            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            # Register conversations from existing message history.
            connection.execute("""
                INSERT OR IGNORE INTO conversations
                (conversation_id, title, created_at, updated_at)
                SELECT
                    conversation_id,
                    'Previous conversation',
                    MIN(created_at),
                    MAX(created_at)
                FROM messages
                GROUP BY conversation_id
            """)

    # ==================================================
    # TASK MANAGEMENT
    # ==================================================

    def create_task(self, task):

        with self.connect() as connection:
            connection.execute("""
                INSERT INTO tasks
                (task_id, request, status, created_at, updated_at, result)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                task["task_id"],
                task["request"],
                task["status"],
                task["created_at"],
                task["updated_at"],
                None
            ))

    def update_task(self, task_id, status, updated_at):

        with self.connect() as connection:
            cursor = connection.execute("""
                UPDATE tasks
                SET status = ?, updated_at = ?
                WHERE task_id = ?
            """, (status, updated_at, task_id))

            if cursor.rowcount == 0:
                raise ValueError("Task not found.")

    def save_result(self, task_id, result, updated_at):

        serialized_result = json.dumps(result)

        with self.connect() as connection:
            cursor = connection.execute("""
                UPDATE tasks
                SET result = ?, updated_at = ?
                WHERE task_id = ?
            """, (serialized_result, updated_at, task_id))

            if cursor.rowcount == 0:
                raise ValueError("Task not found.")

    def get_task(self, task_id):

        with self.connect() as connection:
            connection.row_factory = sqlite3.Row

            row = connection.execute("""
                SELECT * FROM tasks WHERE task_id = ?
            """, (task_id,)).fetchone()

        if row is None:
            return None

        task = dict(row)

        if task["result"] is not None:
            task["result"] = json.loads(task["result"])

        return task

    def get_all_tasks(self):

        with self.connect() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT * FROM tasks ORDER BY created_at DESC
            """).fetchall()

        tasks = []

        for row in rows:
            task = dict(row)

            if task["result"] is not None:
                task["result"] = json.loads(task["result"])

            tasks.append(task)

        return tasks

    # ==================================================
    # CONVERSATION MEMORY
    # ==================================================

    def add_message(self, conversation_id, role, content):

        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("Conversation ID cannot be empty.")

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message content cannot be empty.")

        created_at = datetime.now().isoformat()

        with self.connect() as connection:

            connection.execute("""
                INSERT OR IGNORE INTO conversations
                (conversation_id, title, created_at, updated_at)
                VALUES (?, ?, ?, ?)
            """, (
                conversation_id,
                "New conversation",
                created_at,
                created_at
            ))

            cursor = connection.execute("""
                INSERT INTO messages
                (conversation_id, role, content, created_at)
                VALUES (?, ?, ?, ?)
            """, (conversation_id, role, content, created_at))

            if role == "user":
                connection.execute("""
                    UPDATE conversations
                    SET title = CASE
                        WHEN title = 'New conversation'
                        THEN ?
                        ELSE title
                    END,
                    updated_at = ?
                    WHERE conversation_id = ?
                """, (
                    content[:60],
                    created_at,
                    conversation_id
                ))
            else:
                connection.execute("""
                    UPDATE conversations
                    SET updated_at = ?
                    WHERE conversation_id = ?
                """, (created_at, conversation_id))

            return cursor.lastrowid

    def get_recent_messages(self, conversation_id, limit=10):

        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        with self.connect() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT id, role, content, created_at
                FROM (
                    SELECT id, role, content, created_at
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                )
                ORDER BY id ASC
            """, (conversation_id, limit)).fetchall()

        return [dict(row) for row in rows]

    def get_all_messages(self, conversation_id):

        with self.connect() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT id, role, content, created_at
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id ASC
            """, (conversation_id,)).fetchall()

        return [dict(row) for row in rows]

    # ==================================================
    # MULTIPLE CONVERSATION MANAGEMENT
    # ==================================================

    def create_conversation(self, title="New conversation"):

        conversation_id = str(uuid4())
        now = datetime.now().isoformat()

        with self.connect() as connection:
            connection.execute("""
                INSERT INTO conversations
                (conversation_id, title, created_at, updated_at)
                VALUES (?, ?, ?, ?)
            """, (
                conversation_id,
                title,
                now,
                now
            ))

        return conversation_id

    def get_conversation(self, conversation_id):

        with self.connect() as connection:
            connection.row_factory = sqlite3.Row

            row = connection.execute("""
                SELECT * FROM conversations
                WHERE conversation_id = ?
            """, (conversation_id,)).fetchone()

        return dict(row) if row else None

    # ==================================================
    # RENAME CONVERSATION
    # ==================================================

    def rename_conversation(self, conversation_id, new_title):

        if not isinstance(new_title, str) or not new_title.strip():
            raise ValueError("Conversation title cannot be empty.")

        new_title = new_title.strip()

        with self.connect() as connection:

            cursor = connection.execute("""
                UPDATE conversations
                SET title = ?, updated_at = ?
                WHERE conversation_id = ?
            """, (
                new_title,
                datetime.now().isoformat(),
                conversation_id
            ))

            if cursor.rowcount == 0:
                raise ValueError("Conversation not found.")

        return self.get_conversation(conversation_id)

    # ==================================================
    # DELETE CONVERSATION
    # ==================================================

    def delete_conversation(self, conversation_id):

        with self.connect() as connection:

            cursor = connection.execute("""
                DELETE FROM conversations
                WHERE conversation_id = ?
            """, (conversation_id,))

            if cursor.rowcount == 0:
                raise ValueError("Conversation not found.")

            connection.execute("""
                DELETE FROM messages
                WHERE conversation_id = ?
            """, (conversation_id,))

        return True

    # ==================================================
    # GET ALL CONVERSATIONS
    # ==================================================

    def get_all_conversations(self):

        with self.connect() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT
                    c.conversation_id,
                    c.title,
                    c.created_at,
                    c.updated_at,
                    (
                        SELECT content
                        FROM messages m
                        WHERE m.conversation_id = c.conversation_id
                        ORDER BY m.id DESC
                        LIMIT 1
                    ) AS last_message
                FROM conversations c
                ORDER BY c.updated_at DESC
            """).fetchall()

        return [dict(row) for row in rows]

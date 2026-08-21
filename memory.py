from collections import deque
import sqlite3
import time

class MemoryRouter:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.working_memory = deque(maxlen=20)
        self.db = sqlite3.connect(f"memory_{user_id}.db", check_same_thread=False)
        self._init_db()
    
    def _init_db(self):
        cursor = self.db.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                role TEXT,
                content TEXT
            )
        """)
        self.db.commit()
    
    def write(self, role: str, content: str, tier: str = "working"):
        timestamp = time.time()
        self.working_memory.append({'role': role, 'content': content, 'timestamp': timestamp})
        cursor = self.db.cursor()
        cursor.execute("INSERT INTO conversations (timestamp, role, content) VALUES (?, ?, ?)",
                      (timestamp, role, content))
        self.db.commit()
    
    def read_working(self, limit: int = 10):
        return list(self.working_memory)[-limit:]
    
    def get_context(self, query: str) -> str:
        working = self.read_working(10)
        context = "Recent conversation:\n"
        for msg in working:
            context += f"{msg['role']}: {msg['content']}\n"
        return context
    
    def close(self):
        self.db.close()

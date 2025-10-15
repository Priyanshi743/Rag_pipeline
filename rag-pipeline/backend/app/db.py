import sqlite3
from app import config

class DocumentMetadataDB:
    def __init__(self):
        self.conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
        self._create_table()

    def _create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS metadata (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            chunks INTEGER,
            pages INTEGER
        )
        """)
        self.conn.commit()

    def add_document(self, filename, chunks, pages):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO metadata (filename, chunks, pages) VALUES (?, ?, ?)",
                       (filename, chunks, pages))
        self.conn.commit()

    def get_all_metadata(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM metadata")
        rows = cursor.fetchall()
        return [{"id": r[0], "filename": r[1], "chunks": r[2], "pages": r[3]} for r in rows]

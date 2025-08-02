import sqlite3
from contextlib import contextmanager
from fastapi import HTTPException

class SQLHandler:
    def __init__(self, db_file):
        self.db_file = db_file
        self.init_db()

    def init_db(self):
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    master_folder_id TEXT NOT NULL,
                    folder_id TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    file_content BLOB NOT NULL  -- Store file content as BLOB
                )
            """)
            conn.commit()

    @contextmanager
    def get_db_connection(self):
        connection = sqlite3.connect(self.db_file)
        try:
            yield connection
        finally:
            connection.close()

    def create_document(self, name, master_folder_id, folder_id, document_type, file_content):
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO documents (name, master_folder_id, folder_id, document_type, file_content)
                VALUES (?, ?, ?, ?, ?)
            """, (name, master_folder_id, folder_id, document_type, file_content))
            conn.commit()

    def get_document(self, name, master_folder_id, folder_id, document_type):
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) FROM documents
                WHERE name = ? AND master_folder_id = ? AND folder_id = ? AND document_type = ?
            """, (name, master_folder_id, folder_id, document_type))
            count = cursor.fetchone()[0]
            if count == 0:
                raise HTTPException(status_code=404, detail="Document not found")
            return True

    def update_document(self, name, master_folder_id, folder_id, document_type, new_name, new_master_folder_id, new_folder_id, new_document_type, file_content):
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            if file_content:
                cursor.execute("""
                    UPDATE documents
                    SET name = ?, master_folder_id = ?, folder_id = ?, document_type = ?, file_content = ?
                    WHERE name = ? AND master_folder_id = ? AND folder_id = ? AND document_type = ?
                """, (
                    new_name, new_master_folder_id, new_folder_id, new_document_type, file_content,
                    name, master_folder_id, folder_id, document_type
                ))
            else:
                cursor.execute("""
                    UPDATE documents
                    SET name = ?, master_folder_id = ?, folder_id = ?, document_type = ?
                    WHERE name = ? AND master_folder_id = ? AND folder_id = ? AND document_type = ?
                """, (
                    new_name, new_master_folder_id, new_folder_id, new_document_type,
                    name, master_folder_id, folder_id, document_type
                ))
            conn.commit()

    def delete_document(self, name, master_folder_id, folder_id, document_type):
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM documents
                WHERE name = ? AND master_folder_id = ? AND folder_id = ? AND document_type = ?
            """, (name, master_folder_id, folder_id, document_type))
            conn.commit()

    def list_all_documents(self):
        documents = []
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, master_folder_id, folder_id, document_type FROM documents")
            rows = cursor.fetchall()
            for row in rows:
                documents.append({
                    "name": row[0],
                    "master_folder_id": row[1],
                    "folder_id": row[2],
                    "document_type": row[3]
                })
        return documents
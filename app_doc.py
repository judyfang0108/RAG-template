from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from typing import Optional
from tempfile import NamedTemporaryFile
import os
from model import *
from database import *
from parser import Parser

# Initialize FastAPI app
app = FastAPI()

# Database setup
DATABASE_FILE = "documents.db"

# Initialize the SQLHandler instance
sql_handler = SQLHandler(DATABASE_FILE)

# Initialize DocumentProcessor
document_parser = Parser()

# Endpoint: Create a new document
@app.post("/create")
async def create_document(
    name: str,
    master_folder_id: str,
    folder_id: str,
    document_type: str,
    file: UploadFile = File(...)
):
    """
    Create a new document with the given details and file content.
    """
    # Check if the document already exists
    try:
        sql_handler.get_document(name, master_folder_id, folder_id, document_type)
        # If no exception, document exists
        raise HTTPException(status_code=409, detail="Document already exists")
    except HTTPException as e:
        if e.status_code != 404:
            raise e  # Reraise if it's not the 'not found' error
        
    # If 404, document does not exist, proceed
    # Read the file content only once
    file_content = await file.read()
    # Save the file content as a BLOB in SQLite
    sql_handler.create_document(name, master_folder_id, folder_id, document_type, file_content)
    # Create a temporary file and write the file content to it
    with NamedTemporaryFile(delete=True) as temp_file:
        temp_file.write(file_content)
        temp_file.flush()  # Ensure the file is flushed to disk
        # Pass the temporary file path to the chunk processing function
        doc = Document(
            name=name,
            master_folder_id=master_folder_id,
            folder_id=folder_id,
            document_type=document_type,
            file_path=temp_file.name
        )
        chunks = await document_parser.process_chunk(doc)
    return {
        "name": name,
        "master_folder_id": master_folder_id,
        "folder_id": folder_id,
        "document_type": document_type,
    }

# Endpoint: Update an existing document
@app.put("/update")
async def update_document(
    name: str,
    master_folder_id: str,
    folder_id: str,
    document_type: str,
    new_name: Optional[str] = None,
    new_master_folder_id: Optional[str] = None,
    new_folder_id: Optional[str] = None,
    new_document_type: Optional[str] = None,
    file: Optional[UploadFile] = File(None)
):
    """
    Update an existing document with the provided fields.
    """
    # Check if the document exists
    sql_handler.get_document(name, master_folder_id, folder_id, document_type)
    # Handle file renaming/moving
    target_master_folder_id = new_master_folder_id or master_folder_id
    target_folder_id = new_folder_id or folder_id
    target_name = new_name or name
    target_document_type = new_document_type or document_type
    # Handle file upload if provided
    if file:
        # Read the new file content as bytes
        file_content = await file.read()
        # Update the document in SQLite
        sql_handler.update_document(name, master_folder_id, folder_id, document_type, target_name, target_master_folder_id, target_folder_id, target_document_type, file_content)
    else:
        # Update only the metadata in SQLite
        sql_handler.update_document(name, master_folder_id, folder_id, document_type, target_name, target_master_folder_id, target_folder_id, target_document_type, None)
    # Return the updated document's details
    return {
        "name": target_name,
        "master_folder_id": target_master_folder_id,
        "folder_id": target_folder_id,
        "document_type": target_document_type
    }

# Endpoint: Delete an existing document
@app.delete("/delete")
async def delete_document(
    name: str,
    master_folder_id: str,
    folder_id: str,
    document_type: str
):
    """
    Delete an existing document.
    """
    # Check if the document exists
    sql_handler.get_document(name, master_folder_id, folder_id, document_type)
    # Delete the document from SQLite
    sql_handler.delete_document(name, master_folder_id, folder_id, document_type)
    return {"message": "Document deleted successfully"}

# Endpoint: List all documents
@app.get("/documents/")
async def list_documents():
    """
    List all documents from the SQLite database.
    """
    return sql_handler.list_all_documents()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app_doc:app", host="0.0.0.0", port=8001)
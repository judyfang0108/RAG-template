from pydantic import BaseModel
from typing import List, Dict, Any
from docling_core.types.doc import BoundingBox
import numpy

# Pydantic model for the document
class Document(BaseModel):
    name: str
    master_folder_id: str
    folder_id: str
    document_type: str
    file_path: str

# Pydantic model for the document
class Chunk(BaseModel):
    name: str
    master_folder_id: str
    folder_id: str
    text: str
    page_no: int
    bbox: BoundingBox
    embeddings: Any

    class Config:
        arbitrary_types_allowed = True 
        
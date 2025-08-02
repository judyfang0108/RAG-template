from pymilvus import connections, utility, FieldSchema, CollectionSchema, DataType, Collection
from typing import List, Any
from dataclasses import dataclass
import numpy as np

from model import Chunk
from embeddings import *

import uuid
def generate_uuid_int():
    val = int(uuid.uuid4()) & (2**63 - 1)  # Mask to get a positive 63-bit int
    return val

# ----------------------------
# Milvus Client
# ----------------------------
class MilvusClient:
    def __init__(self, username, password, host, port, database_name):
        self.username = username
        self.password = password
        self.host = host
        self.port = port
        self.database_name = database_name
        self.connect_to_milvus()

    def connect_to_milvus(self):
        try:
            connections.connect(
                user=self.username,
                password=self.password,
                host=self.host,
                port=self.port,
                db_name=self.database_name,
            )
            print("Successfully connected to Milvus.")
        except Exception as e:
            print(f"Failed to connect to Milvus: {e}")
            raise

    def create_collection(self, collection_name: str, drop_if_exists: bool = False):
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
            FieldSchema(name="name", dtype=DataType.VARCHAR, max_length=255),
            FieldSchema(name="master_folder_id", dtype=DataType.VARCHAR, max_length=255),
            FieldSchema(name="folder_id", dtype=DataType.VARCHAR, max_length=255),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="page_no", dtype=DataType.INT32),
            FieldSchema(name="embeddings", dtype=DataType.FLOAT_VECTOR, dim=1536),
        ]
        schema = CollectionSchema(fields=fields, description=collection_name)

        if utility.has_collection(collection_name):
            if drop_if_exists:
                utility.drop_collection(collection_name)
                print(f"Collection '{collection_name}' dropped.")
            else:
                print(f"Collection '{collection_name}' already exists.")
                return Collection(collection_name)

        collection = Collection(name=collection_name, schema=schema, num_shards=3)

        dense_index_params = {
            "metric_type": "COSINE",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 384},
        }

        collection.create_index(field_name="embeddings", index_params=dense_index_params)
        print(f"Collection '{collection_name}' created.")
        return collection


    def insert_chunks(self, collection_name: str, chunks: List[Chunk]):
        collection = Collection(collection_name)
        id =generate_uuid_int()
        for i, chunk in enumerate(chunks):
            # Convert the chunk to a dictionary
            chunk_dict = chunk.dict()
            chunk_dict.pop('bbox')
            chunk_dict['id'] = id+i

            # Validate the data before inserting it into the collection
            try:
                # Insert the data into the collection
                collection.insert(chunk_dict)
            except Exception as e:
                # Handle any exceptions that occur during insertion
                print(f"Error inserting data into collection: {e}")


    def search_by_embedding(self, collection_name: str, embedding: List[float], top_k: int = 5) -> List[dict]:
        collection = Collection(collection_name)
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}
        results = collection.search(
            data=[embedding],
            anns_field="embeddings",
            param=search_params,
            limit=top_k,
            output_fields=["id", "name", "master_folder_id", "folder_id", "text", "page_no"],
        )
        hits = results[0]  
        output = []
        for hit in hits:
            output.append({
                "score": hit.distance,       # similarity score (COSINE distance)
                "id": hit.entity.get("id"),
                "name": hit.entity.get("name"),
                "master_folder_id": hit.entity.get("master_folder_id"),
                "folder_id": hit.entity.get("folder_id"),
                "text": hit.entity.get("text"),
                "page_no": hit.entity.get("page_no"),
            })
        return output



 
 
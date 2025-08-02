
import os
from typing import List
from sklearn.preprocessing import normalize
from openai import OpenAI
import requests
from config import *


def embed_sentences_chunk(sentences: List[str]) -> List[List[float]]:
    response = client.embeddings.create(
        input=sentences,
        model="text-embedding-ada-002" # text-embedding-ada-002 outputs embeddings of size 1536 dimensions
    )
    embeddings = [data.embedding for data in response.data]
    # Normalize embeddings per row:
    norm_embeds = normalize(embeddings)
    return norm_embeds.tolist()

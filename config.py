import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables early
load_dotenv()

os.environ["TOKENIZERS_PARALLELISM"] = "false"
MILVUS_USERNAME=os.environ["MILVUS_USERNAME"]
MILVUS_PASSWORD=os.environ["MILVUS_PASSWORD"]
MILVUS_HOST=os.environ["MILVUS_HOST"]
MILVUS_PORT=os.environ["MILVUS_PORT"]
MILVUS_DATABASE_NAME=os.environ["MILVUS_DATABASE_NAME"]
MILVUS_COLLECTION_NAME=os.environ["MILVUS_COLLECTION_NAME"]

client = OpenAI() 
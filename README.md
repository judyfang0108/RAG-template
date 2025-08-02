# RAG Template

A Retrieval-Augmented Generation (RAG) system template built with FastAPI, Milvus vector database, and OpenAI.

## Features

- Document processing and embedding generation
- Vector similarity search using Milvus
- FastAPI web interface for document upload and querying
- Docker support for easy deployment
- PDF document parsing and text extraction

## Project Structure

```
RAG-template/
├── app_doc.py          # Document processing and upload endpoints
├── app_predict.py      # Prediction and query endpoints
├── config.py           # Configuration and environment variables
├── database.py         # Database operations
├── embeddings.py       # Embedding generation utilities
├── milvus.py          # Milvus vector database operations
├── model.py           # Data models and schemas
├── parser.py          # Document parsing utilities
├── requirements.txt    # Python dependencies
├── documents.db       # SQLite database for document metadata
├── docker/            # Docker configuration
│   └── docker-compose.yml
└── data/              # Sample documents
    └── Virtual_characters.pdf
```

## Setup

### Prerequisites

- Python 3.8+
- Docker and Docker Compose (for Milvus)
- OpenAI API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd RAG-template
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Start Milvus using Docker:
```bash
cd docker
docker-compose up -d
cd ..
```

5. Run the application:
```bash
uvicorn app_doc:app --host 0.0.0.0 --port 8000
```

## Environment Variables

Create a `.env` file with the following variables:

```env
MILVUS_USERNAME=root
MILVUS_PASSWORD=Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530
MILVUS_DATABASE_NAME=rag_database
MILVUS_COLLECTION_NAME=documents
OPENAI_API_KEY=your_openai_api_key_here
```

## API Endpoints

### Document Management
- `POST /upload` - Upload and process documents
- `GET /documents` - List all documents
- `DELETE /documents/{doc_id}` - Delete a document

### Query Interface
- `POST /predict` - Query the RAG system
- `GET /health` - Health check endpoint

## Usage

1. Upload documents through the `/upload` endpoint
2. Query the system using the `/predict` endpoint with your questions
3. The system will retrieve relevant document chunks and generate responses

## Development

### Code Style
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to functions and classes

### Testing
```bash
# Run tests (if available)
python -m pytest

# Check code syntax
python -m py_compile *.py
```

## Docker

The project includes Docker configuration for Milvus vector database:

```bash
cd docker
docker-compose up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

[Add your license information here] 
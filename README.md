# Medical Device QA - AI Backend

## Overview
This project is a professional FastAPI backend designed for an AI Engineering assignment. It processes hierarchical medical device documentation (Markdown) and leverages Google's Gemini LLM to automatically generate rigorous QA test cases based on selected requirements.

## Architecture
The system employs a dual-database architecture to cleanly separate structured metadata from unstructured generative AI outputs:
- **FastAPI**: Serves high-performance, asynchronous REST API endpoints.
- **SQLite (SQLAlchemy)**: Manages structured, relational data including the hierarchical Markdown document nodes (`DocumentNode`), user selections (`Selection`), and many-to-many associations (`SelectionNode`).
- **TinyDB (NoSQL)**: A lightweight document-oriented database used to store flexible JSON payloads, including the LLM prompts and the dynamically generated QA test cases.
- **Pydantic**: Provides robust data validation and serialization for both incoming requests and outgoing API responses.
- **Google Generative AI (Gemini)**: Processes prompt-engineered context to generate strict JSON schemas representing QA test cases.

## Folder Structure
```text
ai_backend_assignment/
├── app/
│   ├── api/
│   │   ├── dependencies.py
│   │   └── endpoints/
│   │       ├── documents.py
│   │       ├── selections.py
│   │       └── testcases.py
│   ├── core/
│   │   ├── config.py
│   │   └── logging_config.py
│   ├── db/
│   │   ├── database.py         # SQLite connection
│   │   └── nosql.py            # TinyDB connection
│   ├── models/
│   │   └── models.py           # SQLAlchemy ORM models
│   ├── schemas/
│   │   └── schemas.py          # Pydantic validation models
│   ├── services/
│   │   ├── document_service.py # Database logic for nodes
│   │   ├── gemini_service.py   # LLM execution
│   │   ├── markdown_parser.py  # Markdown parsing algorithm
│   │   └── prompt_service.py   # Prompt engineering & formatting
│   └── main.py                 # FastAPI application entrypoint
├── tests/
│   ├── conftest.py             # Pytest configuration & DB mocks
│   ├── test_api.py             # Integration tests
│   ├── test_parser.py          # Unit tests for the markdown parser
│   └── test_tinydb.py          # Unit tests for NoSQL operations
├── .env                        # Environment variables
├── .gitignore
├── requirements.txt            # Frozen dependencies
└── README.md
```

## Setup
1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

## Environment Variables
The application requires a `.env` file at the root of the project.
```env
# Google Gemini API Key required for generating QA Test Cases
GEMINI_API_KEY="your_api_key_here"
```

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/documents` | Returns all top-level document headings. |
| `GET` | `/documents/{id}` | Returns a specific document node and its nested children recursively. |
| `GET` | `/documents/search/?query={string}` | Searches document headings and bodies for partial keywords. |
| `POST` | `/selection` | Persists a list of selected node IDs into a single Selection group. |
| `GET` | `/selection/{id}` | Retrieves a saved Selection and its associated Document nodes. |
| `GET` | `/testcases/{selection_id}` | Retrieves generated QA outputs from TinyDB by Selection ID. |
| `GET` | `/testcases/node/{node_id}` | Retrieves generated QA outputs from TinyDB by Document Node ID. |

*(Note: Explore the automatic interactive Swagger UI by visiting `http://localhost:8000/docs` while the server is running).*

## Example Requests

**Search for a document:**
```bash
curl -X 'GET' 'http://localhost:8000/documents/search/?query=safety'
```

**Save a user selection:**
```bash
curl -X 'POST' 'http://localhost:8000/selection' \
-H 'Content-Type: application/json' \
-d '{
  "name": "Safety Requirements Phase 1",
  "node_ids": [12, 15, 18]
}'
```

**Retrieve Generated Test Cases:**
```bash
curl -X 'GET' 'http://localhost:8000/testcases/1'
```

## Future Improvements
- **Generation Endpoint**: Hook up the Gemini Service (`generate_text`) to a new FastAPI route (`POST /generate`) to dynamically ingest a Selection ID, retrieve its text, prompt the LLM, and save the result to TinyDB in one API call.
- **User Authentication**: Add JWT authentication to scope Selections and Test Cases to specific users.
- **Advanced Markdown Support**: Extend the Markdown parser to handle deeply nested lists, blockquotes, and complex table structures.
- **Rate Limiting & Background Tasks**: Push the LLM generation task to a background worker (e.g., Celery/Redis) to prevent HTTP timeouts on massive document generations and manage API rate limits safely.

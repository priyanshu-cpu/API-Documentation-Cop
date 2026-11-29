# API Documentation Copilot

A RAG-powered backend for asking natural-language questions about API documentation.

Upload a PDF, ask a question, and receive an AI-generated answer with numbered source references and page numbers. Built with FastAPI, LangChain, Ollama, Chroma, and Google Gemini.

## Features

- **User Authentication** — Account registration, password hashing, and JWT-based login.
- **PDF Ingestion** — Upload and index PDF documentation up to 10 MiB.
- **Document Ownership** — Authenticated users can query their own uploaded documents.
- **Semantic Search** — Retrieve relevant passages using locally generated embeddings.
- **AI-Powered Answers** — Generate answers using retrieved context and Google Gemini.
- **Source References** — Return source IDs, filenames, and page numbers alongside answers.
- **Persistent Storage** — Store user and document metadata in PostgreSQL and embeddings in Chroma.
- **Database Migrations** — Manage schema changes through Alembic.
- **Interactive API Documentation** — Explore endpoints through Swagger UI and ReDoc.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.13+ |
| API Framework | FastAPI |
| Validation | Pydantic |
| Configuration | Pydantic Settings |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | PyJWT, pwdlib with Argon2 |
| RAG Orchestration | LangChain |
| PDF Extraction | PyMuPDFLoader |
| Embeddings | Ollama — `nomic-embed-text:latest` |
| Vector Store | Chroma |
| Answer Generation | Google Gemini |

## Architecture

### Document Ingestion

```text
Authenticated PDF Upload
          |
          v
Page-by-Page Text Extraction
          |
          v
Overlapping Text Chunks
          |
          v
Local Embedding Generation — Ollama
          |
          v
Chroma Storage with Document and Page Metadata
```

### Question Answering

```text
Question + Document ID
          |
          v
Authentication and Ownership Check
          |
          v
Document-Filtered Semantic Retrieval
          |
          v
Retrieved Context + Question → Gemini
          |
          v
Answer + Structured Source References
```

The generation prompt instructs the model to answer from the supplied context, cite source numbers, and acknowledge when the documentation does not contain the answer.

Embeddings are generated locally through Ollama. The question and retrieved document excerpts are sent to Google's API for answer generation.

## Project Structure

```text
app/
├── main.py              # Application setup and lifecycle
├── config.py            # Environment-based configuration
├── database.py          # Database engine and sessions
├── models.py            # User and document models
├── schemas.py           # Request and response schemas
├── auth.py              # Password hashing and JWT authentication
├── routers/
│   ├── user.py          # Registration, login, and profile
│   ├── documents.py     # PDF upload endpoint
│   └── chat.py          # Document question answering
└── rag/
    ├── components.py    # Embeddings, vector store, splitter, and LLM
    ├── ingestion.py     # PDF extraction and indexing
    └── retrieval.py     # Retrieval and answer generation

alembic/                 # Database migrations
alembic.ini              # Alembic configuration
pyproject.toml           # Project metadata and dependencies
requirements.txt         # Pinned dependencies
uv.lock                  # Dependency lockfile
```

## Getting Started

### Prerequisites

- Python 3.13 or later
- PostgreSQL with a database created for the application
- Ollama installed and running
- A Google API key with access to your chosen Gemini model

Run the following commands from the project root.

### 1. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on **Windows PowerShell**:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate it on **macOS/Linux**:

```bash
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Set Up the Embedding Model

```bash
ollama pull nomic-embed-text:latest
```

Ensure Ollama is running. If it is not already running through the desktop application, start it in a separate terminal:

```bash
ollama serve
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```dotenv
GOOGLE_API_KEY=your_google_api_key
LLM_MODEL=your_available_gemini_model_id

SECRET_KEY=replace_with_a_random_secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
ALGORITHM=HS256

DB_URL=postgresql+psycopg://username:password@localhost:5432/api_copilot
```

| Variable | Purpose |
|---|---|
| `GOOGLE_API_KEY` | API key for Google Gemini |
| `LLM_MODEL` | Gemini model identifier available to your API key |
| `SECRET_KEY` | Secret used to sign JWTs |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime in minutes |
| `ALGORITHM` | JWT signing algorithm |
| `DB_URL` | PostgreSQL connection URL |

Generate a signing secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into `SECRET_KEY`. Keep `.env` out of version control.

### 5. Apply Database Migrations

```bash
alembic upgrade head
```

### 6. Start the Application

```bash
uvicorn app.main:app --reload
```

Explore the API:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| `POST` | `/users/register` | Create an account | Public |
| `POST` | `/users/token` | Obtain an access token | Public |
| `GET` | `/users/me` | Retrieve the current user | Required |
| `POST` | `/documents/upload` | Upload and index a PDF | Required |
| `POST` | `/chat/ask` | Ask a question about a document | Required |

Protected endpoints use bearer-token authentication:

```http
Authorization: Bearer <access_token>
```

## Usage

### 1. Register an Account

Send a JSON request to `POST /users/register`:

```json
{
  "username": "demo_user",
  "password": "example-password-123"
}
```

### 2. Sign In

Send form-encoded `username` and `password` fields to `POST /users/token`.

Response format:

```json
{
  "access_token": "<jwt_access_token>",
  "token_type": "bearer"
}
```

When using Swagger UI, select **Authorize** and enter your credentials to authenticate subsequent requests.

### 3. Upload API Documentation

Call `POST /documents/upload` with the PDF in the multipart `file` field.

Illustrative response:

```json
{
  "message": "Document indexed successfully.",
  "document_id": 1,
  "filename": "api-reference.pdf",
  "total_chunks": 24
}
```

Save the returned `document_id` for question-answering requests.

### 4. Ask a Question

Send a JSON request to `POST /chat/ask`:

```json
{
  "document_id": 1,
  "question": "How do I authenticate requests to this API?"
}
```

Illustrative response; the answer depends on the uploaded documentation:

```json
{
  "answer": "Include your access token in the Authorization header using the Bearer scheme [1].",
  "sources": [
    {
      "source_id": 1,
      "filename": "api-reference.pdf",
      "page": 3
    }
  ]
}
```

## Implementation Details

### Document Processing

- Extracts text page by page.
- Splits text into 800-character chunks with 100-character overlap.
- Attaches document IDs, original filenames, and one-based page numbers to chunks.
- Processes uploaded PDFs through temporary files.

### Retrieval and Generation

- Generates embeddings using Ollama.
- Retrieves up to two relevant chunks filtered by document ID.
- Combines retrieved context with the user's question.
- Returns generated text alongside structured source metadata.

### Data Storage

- **PostgreSQL:** User accounts and document metadata.
- **Chroma:** Document chunks and embeddings, persisted under `data/chroma_db`.
- **Alembic:** Versioned relational database migrations.

## Continued Development

I’m actively improving this project as I deepen my experience with backend engineering and retrieval-augmented generation. Ongoing development focuses on retrieval quality, reliability, automated testing, and developer experience.
# Scope 1 — Knowledge-Grounded AI Assistant

## Overview

Scope 1 implements a Retrieval-Augmented Generation (RAG) assistant for Alumnx AI Labs.

The assistant answers user questions using the provided Alumnx AI Labs Knowledge Base rather than relying on unsupported assumptions or general model knowledge.

It also maintains conversation history and tracks AI usage.

## Architecture

```text
User
  |
  v
FastAPI Chat API
  |
  v
Conversation Manager
  |-- Create conversation
  |-- Retrieve conversation history
  |
  v
Query Processing
  |
  v
Gemini Embedding Model
  |
  v
PostgreSQL + pgvector
  |-- Vector similarity search
  |-- Retrieve relevant KB chunks
  |
  v
Context Assembly
  |
  v
Gemini Generation Model
  |
  v
Grounded AI Response
  |
  v
Conversation History + Usage Tracking
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL 17.5 |
| Vector search | pgvector |
| Embeddings | Gemini Embedding API |
| Response generation | Gemini API |
| ORM / database access | SQLAlchemy |
| Configuration | python-dotenv |

## Knowledge Base

The assistant uses the Alumnx AI Labs overview document as its knowledge source.

The ingestion pipeline:

1. Loads the knowledge base document.
2. Extracts its text.
3. Splits the content into overlapping chunks.
4. Generates vector embeddings.
5. Stores the chunks and embeddings in PostgreSQL.
6. Retrieves relevant chunks through vector similarity search.

The current knowledge base ingestion produced 44 chunks.

## Database Structure

The Scope 1 database uses the following tables:

| Table | Purpose |
|---|---|
| `knowledge_chunks` | Stores knowledge base chunks and embeddings |
| `conversations` | Stores conversation records |
| `chat_messages` | Stores user and assistant messages |
| `ai_usage` | Tracks token usage and estimated costs |

## API Endpoints

### 1. Create Conversation

`POST /api/scope-1/conversations`

Creates a new conversation and returns its conversation ID.

### 2. Chat

`POST /api/scope-1/chat`

Accepts a user message and conversation ID, retrieves relevant knowledge, generates a grounded response, and saves the conversation history.

### 3. Retrieve Conversation

`GET /api/scope-1/conversations/{conversation_id}`

Retrieves the messages associated with an existing conversation.

## Conversation Memory

Conversation history is persisted in PostgreSQL.

When a user continues an existing conversation, previous messages can be retrieved and used as context for subsequent responses.

## AI Usage Tracking

The `ai_usage` table tracks:

- Input tokens.
- Output tokens.
- Total tokens.
- Estimated input cost.
- Estimated output cost.
- Estimated total cost.
- Model and usage information.

The project uses Gemini's free tier. Estimated costs are recorded as zero for free-tier usage.

Embedding usage tracking has been implemented but has not yet been independently verified.

## Grounding and Reliability

The assistant retrieves relevant knowledge base content before generating an answer.

This helps keep responses aligned with the supplied company information and reduces unsupported answers.

## Current Limitations

- Answers depend on the coverage and quality of the supplied knowledge base.
- Embedding usage tracking still requires verification.
- The frontend integration is pending.
- Cost estimates currently reflect the free-tier configuration.

## Future Improvements

- Improve retrieval relevance and ranking.
- Add stronger evaluation for grounded responses.
- Expand knowledge base ingestion.
- Complete frontend integration.
- Add richer usage and conversation analytics.
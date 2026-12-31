\# Alumnx AI Copilot



An AI-powered assistant for Alumnx AI Labs that combines knowledge-grounded conversations, resume analysis, job matching, and feedback analytics in one application.



\## Features



\### Scope 1 — Knowledge-Grounded AI Assistant

\- Answers questions using the Alumnx AI Labs knowledge base.

\- Uses embeddings, vector search, and Retrieval-Augmented Generation (RAG).

\- Maintains conversation history.

\- Tracks AI usage and estimated costs.



\### Scope 2 — Resume Analysis and Job Matching

\- Accepts PDF and DOCX resumes.

\- Extracts skills, education, and experience.

\- Integrates with the Alumnx Jobs MCP server.

\- Ranks relevant jobs and explains matching and missing skills.

\- Does not publish jobs.



\### Scope 3 — Feedback and Admin Analytics

\- Collects Happy, Neutral, and Not Happy feedback.

\- Evaluates sentiment using Gemini when human feedback is unavailable.

\- Separates human-provided feedback from AI-evaluated sentiment.

\- Displays feedback, sentiment, usage, and conversation analytics.



\## Architecture



```mermaid

flowchart TD

&#x20;   U\[User] --> F\[Next.js Frontend]

&#x20;   F --> API\[FastAPI Backend]

&#x20;   API --> S1\[Scope 1: RAG Assistant]

&#x20;   API --> S2\[Scope 2: Resume and Job Matching]

&#x20;   API --> S3\[Scope 3: Feedback and Analytics]

&#x20;   S1 --> KB\[Knowledge Base]

&#x20;   S1 --> DB\[(PostgreSQL + pgvector)]

&#x20;   S2 --> MCP\[Alumnx Jobs MCP Server]

&#x20;   S2 --> DB

&#x20;   S3 --> GEM\[Gemini Sentiment Analysis]

&#x20;   S3 --> DB

&#x20;   DB --> A\[Admin Dashboard]

```



\## Technology Stack



| Layer | Technologies |

|---|---|

| Frontend | Next.js, TypeScript, Tailwind CSS |

| Backend | Python, FastAPI |

| Database | PostgreSQL, SQLAlchemy, pgvector |

| AI | Google Gemini, embeddings, RAG |

| Resume Processing | PyMuPDF, python-docx |

| Job Integration | Model Context Protocol (MCP) |

| Analytics | Recharts |



\## Project Structure



```text

Alumnx-AI-Copilot/

├── backend/

│   ├── scope\_1/

│   │   ├── app/

│   │   ├── knowledge\_base/

│   │   └── README.md

│   ├── scope\_2/

│   │   ├── app/

│   │   └── README.md

│   ├── scope\_3/

│   │   ├── app/

│   │   └── README.md

│   └── requirements.txt

├── frontend/

│   ├── src/

│   ├── public/

│   └── package.json

└── README.md

```



\## Getting Started



\### Prerequisites

\- Python 3.11 or compatible version

\- Node.js and npm

\- PostgreSQL with the pgvector extension

\- Google Gemini API key

\- Alumnx Jobs MCP server URL



\### 1. Clone the Repository



```bash

git clone https://github.com/Ashishgargnotgonnaloose2248/Alumnx-AI-Copilot.git

cd Alumnx-AI-Copilot

```



\### 2. Backend Setup



```bash

cd backend

python -m venv venv

```



Activate the environment on Windows:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

pip install -r requirements.txt

```



Create `backend/.env` with your own credentials:



```dotenv

DATABASE\_URL=your\_postgresql\_connection\_string

GEMINI\_API\_KEY=your\_gemini\_api\_key

ALUMNX\_MCP\_URL=your\_alumnx\_mcp\_server\_url

```



Configure PostgreSQL and pgvector, create the application database, and follow the database and knowledge-base setup instructions in the Scope 1 README.



Start the backend:



```bash

uvicorn scope\_1.app.main:app --reload

```



Backend API documentation: http://127.0.0.1:8000/docs



Health check: http://127.0.0.1:8000/health



\### 3. Frontend Setup



Open another terminal:



```bash

cd frontend

npm install

```



Create `frontend/.env.local`:



```dotenv

NEXT\_PUBLIC\_API\_BASE\_URL=http://127.0.0.1:8000

```



Start the frontend:



```bash

npm run dev

```



Open http://localhost:3000.



\## API Overview



| Scope | Method | Endpoint | Purpose |

|---|---|---|---|

| Scope 1 | POST | `/api/scope-1/conversations` | Create conversation |

| Scope 1 | POST | `/api/scope-1/chat` | Send a chat message |

| Scope 1 | GET | `/api/scope-1/conversations/{conversation\_id}` | Retrieve conversation |

| Scope 2 | POST | `/api/scope-2/analyze-resume` | Analyze resume and find jobs |

| Scope 3 | POST | `/api/scope-3/feedback/` | Submit user feedback |

| Scope 3 | POST | `/api/scope-3/sentiment/evaluate` | Evaluate conversation sentiment |

| Scope 3 | GET | `/api/scope-3/analytics/` | Retrieve analytics |



\## Implementation Notes



\- Job match percentages represent skill overlap, not the probability of getting hired.

\- Scanned PDFs requiring OCR are not currently supported.

\- AI-generated sentiment is stored separately from human feedback.

\- Gemini API usage depends on applicable free-tier quotas and limits.

\- The MCP integration uses an allowlist of permitted job-search tools.



\## Security



\- Store API keys, database credentials, and MCP URLs in environment variables.

\- Do not upload `.env` or `.env.local` files.

\- Do not commit real user resumes or confidential information.

\- Protect administrative analytics with authentication before production deployment.



\## Detailed Documentation



\- \[Scope 1 — Knowledge-Grounded AI Assistant](backend/scope\_1/README.md)

\- \[Scope 2 — Resume Analysis and Job Matching](backend/scope\_2/README.md)

\- \[Scope 3 — Feedback and Admin Analytics](backend/scope\_3/README.md)



\## License



This repository is provided for project demonstration and evaluation.




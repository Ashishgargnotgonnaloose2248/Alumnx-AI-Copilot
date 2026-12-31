# Scope 2 — Resume Analysis & Job Matching

## Overview

Scope 2 enables users to upload their resumes, extract relevant professional information, discover suitable job opportunities, and understand how well their profiles match available positions.

The system integrates with the Alumnx Jobs MCP server to retrieve real job listings and uses a deterministic skill-matching algorithm to rank opportunities.

## Architecture

```text
User
  |
  v
FastAPI Resume API
  |
  v
Resume Parser
  |-- PDF extraction (PyMuPDF)
  |-- DOCX extraction (python-docx)
  |
  v
Resume Analyzer
  |-- Skills
  |-- Education
  |-- Experience
  |
  v
Alumnx Jobs MCP Server
  |-- Search jobs by resume
  |
  v
Job Matcher
  |-- Skill normalization
  |-- Matching skills
  |-- Missing skills
  |-- Match percentage
  |
  v
Match Explainer
  |-- Match summary
  |-- Skill gap analysis
  |-- Recommended next steps
  |
  v
JSON Response
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Resume parsing | PyMuPDF, python-docx |
| Job integration | MCP SDK |
| Job matching | Python, regular expressions |
| Configuration | python-dotenv |

## API Endpoint

### Analyze Resume

`POST /api/scope-2/analyze-resume`

**Request:**
- Upload a PDF or DOCX resume.
- Optional query parameter: `top_n` (default: 10, range: 1–50).

**Example:**

```text
POST /api/scope-2/analyze-resume?top_n=10
```

The endpoint accepts a multipart/form-data file upload.

**Response includes:**
- Extracted resume skills.
- Education and experience information.
- Total jobs retrieved.
- Ranked matching jobs.
- Matching and missing skills.
- Skill match percentage.
- Match explanations.
- Recommended next steps.

## Resume Processing

1. Validate the uploaded file.
2. Extract text from PDF or DOCX.
3. Identify skills, qualifications, and experience.
4. Send resume text to the Alumnx Jobs MCP server.
5. Retrieve job listings.
6. Calculate skill overlap for each job.
7. Rank jobs by match percentage.
8. Generate explanations and recommendations.

## Job Matching Methodology

The matching algorithm compares normalized resume skills against the skills required by each job.

**Formula:**

Match Percentage = (Matching Skills / Total Required Skills) × 100

Skill normalization handles common variations such as:
- JS → JavaScript
- TS → TypeScript
- Sklearn → Scikit-learn
- Postgres → PostgreSQL
- Lang Chain → LangChain

The percentage represents skill overlap, not the probability of getting hired.

## MCP Integration & Security

The backend connects to the Alumnx Jobs MCP server using the `ALUMNX_MCP_URL` environment variable.

Only the following read-only tools are permitted:

- `search_jobs_by_resume`
- `search_jobs_by_keyword`
- `get_recent_jobs`
- `get_alumni_jobs`

The `post_job` tool is explicitly blocked.

Additional safeguards:
- MCP URL is stored in the backend `.env` file.
- Secrets are excluded from version control.
- MCP calls have a 30-second timeout.
- Uploaded resumes are limited to 10 MB.
- Only PDF and DOCX formats are supported.
- Scanned PDFs requiring OCR are not supported.

## Error Handling

| HTTP Status | Meaning |
|---|---|
| 200 | Resume processed successfully |
| 400 | Unsupported or invalid resume |
| 413 | File exceeds 10 MB |
| 502 | Job search service failure |
| 500 | Unexpected server error |

## Current Limitations

- Resume analysis uses rule-based extraction.
- Job matching currently uses skill overlap rather than semantic similarity.
- OCR for scanned resumes is not supported.
- Total experience duration may remain unavailable when dates cannot be reliably interpreted.

## Future Improvements

- Semantic job matching.
- Better experience-duration extraction.
- OCR support for scanned resumes.
- Persistent resume and job-match history.
- Frontend integration and interactive job recommendations.
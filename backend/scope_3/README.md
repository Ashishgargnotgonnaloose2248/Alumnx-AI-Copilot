
# Scope 3 — Admin Analytics and Feedback Management

## 1. Overview

Scope 3 implements the feedback collection, sentiment analysis, and administrative analytics module of the Alumnx AI Copilot.

The objective is to provide administrators with measurable insights into user satisfaction, AI response quality, application usage, and token consumption.

The module collects explicit user feedback and performs AI-based sentiment evaluation when applicable human feedback is unavailable.

It uses the existing PostgreSQL database and shared database connection established in Scope 1.

## 2. Architecture

Scope 3 follows a modular service-based architecture within the existing FastAPI backend.

### Main Components

- **Feedback API:** Accepts and stores explicit user feedback.
- **Sentiment API:** Evaluates user message sentiment using Gemini.
- **Analytics Service:** Aggregates feedback, sentiment, token usage, cost, and conversation statistics.
- **Analytics API:** Exposes consolidated analytics to the frontend dashboard.
- **PostgreSQL:** Stores feedback, sentiment, and shared application data.

### Processing Workflow

1. Users submit feedback through the feedback API.
2. Feedback is validated and stored in PostgreSQL.
3. When applicable human feedback is unavailable, the sentiment API retrieves the relevant user message.
4. Gemini classifies the message as Positive, Neutral, or Negative.
5. AI-evaluated sentiment is stored separately from human feedback.
6. Token usage is recorded in the shared `ai_usage` table.
7. The analytics service aggregates the stored information.
8. The admin analytics endpoint returns the consolidated dashboard data.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Database ORM | SQLAlchemy |
| AI Model | Gemini Flash Lite |
| Data Validation | Pydantic |
| API Documentation | Swagger UI |
| Query Execution | SQLAlchemy Text Queries |

## 4. Project Structure

```text
scope_3/
│
├── app/
│   ├── api/
│   │   ├── feedback.py
│   │   ├── sentiment.py
│   │   └── analytics.py
│   │
│   ├── core/
│   │
│   ├── database/
│   │   └── connection.py
│   │
│   ├── schemas/
│   │   ├── feedback.py
│   │   └── sentiment.py
│   │
│   └── services/
│       ├── feedback_service.py
│       ├── sentiment_service.py
│       └── analytics_service.py
│
├── scripts/
├── tests/
└── README.md
```

## 5. Database Design

Scope 3 uses the existing `alumnx_ai` PostgreSQL database.

Three additional tables are introduced.

### 5.1 feedback_categories

Stores predefined feedback categories.

| Column | Description |
|---|---|
| id | Primary key |
| category_name | Unique category name |
| description | Category description |
| created_at | Creation timestamp |

Predefined categories include:

- Response Quality
- Accuracy
- Relevance
- Completeness
- Response Speed
- Job Recommendations
- Other

### 5.2 user_feedback

Stores feedback explicitly provided by users.

| Column | Description |
|---|---|
| id | Primary key |
| conversation_id | Associated conversation |
| message_id | Associated message, if provided |
| feedback_type | Happy, Neutral, or Not Happy |
| category_id | Associated feedback category |
| comments | Optional user comments |
| source | Human-provided |
| created_at | Submission timestamp |

The `source` field is restricted to `human_provided`.

### 5.3 conversation_sentiment

Stores AI-generated sentiment evaluations separately.

| Column | Description |
|---|---|
| id | Primary key |
| conversation_id | Associated conversation |
| message_id | Evaluated user message |
| sentiment | Positive, Neutral, or Negative |
| confidence | Model confidence score |
| source | AI-evaluated |
| model_name | Gemini model identifier |
| created_at | Evaluation timestamp |

The `source` field is restricted to `ai_evaluated`.

### 5.4 Shared Database Tables

Scope 3 also accesses existing tables created by Scope 1:

- `conversations`
- `chat_messages`
- `ai_usage`

This avoids duplicating conversation history and usage records.

## 6. Feedback Management

The feedback module accepts explicit user feedback through a REST API.

### Supported Feedback Types

- Happy
- Neutral
- Not Happy

### Feedback Processing

1. Validate the incoming request using Pydantic.
2. Verify that the conversation exists.
3. Validate the optional message and category references.
4. Insert the feedback record.
5. Store its source as `human_provided`.
6. Return the generated feedback ID and timestamp.

### API Endpoint

`POST /api/scope-3/feedback/`

Example request:

```json
{
    "conversation_id": 1,
    "message_id": null,
    "feedback_type": "happy",
    "category_id": 1,
    "comments": "The answer was clear and helpful."
}
```

Example response:

```json
{
    "success": true,
    "feedback_id": 1,
    "conversation_id": 1,
    "feedback_type": "happy",
    "source": "human_provided"
}
```

## 7. AI-Based Sentiment Analysis

The sentiment module uses Gemini Flash Lite to classify the sentiment expressed in user messages.

### Classification Categories

| Sentiment | Description |
|---|---|
| Positive | Expresses satisfaction or positive emotion |
| Neutral | No clear positive or negative sentiment |
| Negative | Expresses dissatisfaction or negative emotion |

### Sentiment Processing Workflow

1. Receive a conversation ID and optional message ID.
2. Retrieve the corresponding user message from PostgreSQL.
3. Verify that the message belongs to the specified conversation.
4. Check whether applicable human feedback already exists.
5. Skip AI evaluation if human feedback is available.
6. Otherwise, send the message to Gemini.
7. Parse and validate the returned JSON.
8. Store sentiment and confidence in `conversation_sentiment`.
9. Track the model's token usage.

### API Endpoint

`POST /api/scope-3/sentiment/evaluate`

Example request:

```json
{
    "conversation_id": 1,
    "message_id": 1
}
```

The message ID is optional.

Example response when human feedback already exists:

```json
{
    "success": true,
    "skipped": true,
    "reason": "Human feedback already exists.",
    "source": "human_provided"
}
```

This safeguard prevents unnecessary AI evaluations when applicable human feedback is already available.

## 8. Admin Analytics

The analytics module aggregates data from the feedback, sentiment, conversation, and usage tables.

### 8.1 Feedback Analytics

Provides:

- Total feedback submissions.
- Happy, Neutral, and Not Happy counts.
- Feedback category distribution.
- Daily feedback trends.

### 8.2 Sentiment Analytics

Separates two independent sources:

**Human Provided**
- Explicit feedback submitted by users.
- Happy, Neutral, and Not Happy classifications.

**AI Evaluated**
- Sentiment inferred using Gemini.
- Positive, Neutral, and Negative classifications.
- AI confidence scores stored in the database.

The two sources are never combined into a single classification dataset.

### 8.3 Token and Cost Analytics

Uses the shared `ai_usage` table to calculate:

- Total input tokens.
- Total output tokens.
- Total token consumption.
- Estimated API cost.
- Actual API cost.
- Number of AI operations.
- Daily token and cost trends.

The current free-tier implementation records zero cost values. These are tracking values, not independently verified provider billing figures.

### 8.4 Conversation Analytics

Provides:

- Total conversations.
- Conversations created today.
- Conversations created in the last seven days.
- Total messages.
- User messages.
- Assistant messages.

## 9. Analytics API

### Endpoint

`GET /api/scope-3/analytics/`

The endpoint returns consolidated analytics through a single API response.

### Response Structure

```json
{
    "success": true,
    "feedback": {
        "feedback_summary": {},
        "category_breakdown": [],
        "sentiment_sources": {},
        "feedback_trends": []
    },
    "usage": {
        "summary": {},
        "trends": []
    },
    "conversations": {}
}
```

The actual response contains aggregated database values rather than the empty illustrative objects shown above.

This endpoint is designed to simplify frontend integration by providing the admin dashboard with all major analytics through one request.

## 10. Token Usage Tracking

Scope 3 reuses the usage-tracking implementation from Scope 1.

The sentiment analysis service records:

- Input tokens.
- Output tokens.
- Total tokens.
- Model name.
- Operation type.
- Billing tier.
- Estimated and actual cost fields.

Sentiment operations are identified using:

`sentiment_analysis`

This maintains a shared usage history across the different project scopes.

## 11. Security and Validation

The implementation includes:

- Environment-based Gemini API key configuration.
- Parameterized SQL queries.
- Pydantic request validation.
- Conversation existence checks.
- Message-to-conversation association checks.
- Feedback category validation.
- Separate storage for human and AI-generated records.
- Restrictions on feedback and sentiment source values.
- Human-feedback safeguard to avoid unnecessary AI evaluation.

Administrative authorization is still required before exposing analytics in a production deployment.

## 12. Testing and Verification

The following functionality has been implemented and verified:

| Test | Result |
|---|---|
| Feedback API registration | Passed |
| Feedback submission | Passed |
| Human feedback persistence | Tested through API |
| Sentiment API registration | Passed |
| Human-feedback skip safeguard | Passed |
| Analytics API registration | Passed |
| Feedback aggregation | Passed |
| Category aggregation | Passed |
| Human/AI source separation | Passed |
| Token usage aggregation | Passed |
| Daily usage trends | Passed |
| Conversation statistics | Passed |
| Combined analytics response | HTTP 200 |

A separate live Gemini sentiment-generation and database-persistence test remains pending.

## 13. Current Limitations and Future Improvements

- Implement admin authentication and role-based access control.
- Integrate analytics with the frontend dashboard.
- Add date-range and category filters.
- Implement interactive charts and visualizations.
- Add automated sentiment evaluation when applicable human feedback is absent.
- Add broader automated tests for sentiment classification and analytics.
- Improve cost reporting using verified provider billing data when available.

## 14. Conclusion

Scope 3 provides the feedback management and analytics foundation for Alumnx AI Copilot.

It combines explicit user feedback, AI-based sentiment evaluation, token usage tracking, and conversation analytics within a shared PostgreSQL-backed architecture.

The module exposes a consolidated analytics API, enabling the frontend admin dashboard to present application usage and user satisfaction insights in one place.
```

This version follows a more consistent engineering-documentation structure, like the other two scopes, and distinguishes **implemented, verified, and pending** functionality accurately.
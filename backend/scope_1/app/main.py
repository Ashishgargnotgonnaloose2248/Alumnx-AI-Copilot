
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from scope_1.app.api.routes import router as scope_1_router
from scope_2.app.api.resume import router as scope_2_router
from scope_3.app.api.feedback import router as scope_3_feedback_router
from scope_3.app.api.sentiment import router as scope_3_sentiment_router   
from scope_3.app.api.analytics import router as scope_3_analytics_router

app = FastAPI(
    title="Alumnx AI Copilot",
    description="Unified AI assistant for Alumnx AI Labs.",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Scope 1: Knowledge-grounded AI chat
app.include_router(scope_1_router)

# Scope 2: Resume analysis and job matching
app.include_router(scope_2_router)

# Scope 3: User feedback and analytics
app.include_router(scope_3_feedback_router)

# Scope 3: Sentiment analysis
app.include_router(scope_3_sentiment_router)

# Scope 3: Admin analytics
app.include_router(scope_3_analytics_router)


@app.get("/")
def root():
    return {
        "message": "Alumnx AI Copilot API is running."
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

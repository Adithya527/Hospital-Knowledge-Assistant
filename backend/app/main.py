
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.llm import ask_llm


# Create the FastAPI application
app = FastAPI(
    title="Hospital Knowledge Assistant",
    description="RAG-based hospital document question-answering system",
    version="1.0.0"
)


# Allow communication with the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Define the question request structure
class QuestionRequest(BaseModel):
    question: str


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Hospital Knowledge Assistant API is running!"
    }


# Health-check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# RAG question-answering endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):

    # Validate the question
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    # Get the answer from our RAG pipeline
    result = ask_llm(request.question)

    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"]
    }

"""
HTTP API: POST /ask -> { answer, sources }.

    uvicorn api:app --reload
    curl -s localhost:8000/ask -H 'content-type: application/json' \
         -d '{"question": "how do we avoid double charges?"}'
"""
from fastapi import FastAPI
from pydantic import BaseModel

from generate import ask

app = FastAPI(title="RAG over markdown notes")


class Query(BaseModel):
    question: str


class Answer(BaseModel):
    answer: str
    sources: list[str]


@app.post("/ask", response_model=Answer)
def ask_endpoint(q: Query):
    answer, sources, _usage = ask(q.question)
    return Answer(answer=answer, sources=sources)

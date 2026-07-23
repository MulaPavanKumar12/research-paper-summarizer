"""
main.py
-------
FastAPI backend for the Research Paper Summarizer.

Endpoints:
  POST /upload            -> upload a PDF, returns a paper_id
  GET  /analyze/{paper_id} -> summary, key contributions, limitations, future work
  GET  /quiz/{paper_id}    -> quiz questions
  POST /ask/{paper_id}     -> ask a free-form question about the paper
  GET  /health             -> simple health check
"""

import os
import shutil
import uuid

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import rag_pipeline as rp

UPLOAD_DIR = "uploaded_papers"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="Research Paper Summarizer API")

# Allow the frontend (served from anywhere, e.g. file:// or localhost:5500) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store: paper_id -> {"chunks": [...], "vectorstore": FAISS index}
# NOTE: this resets whenever the server restarts. For production, persist
# the FAISS index to disk (vectorstore.save_local / .load_local).
PAPERS: dict = {}


class AskRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload_paper(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    paper_id = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{paper_id}.pdf")

    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    chunks = rp.load_and_split_pdf(save_path)
    vectorstore = rp.build_vectorstore(chunks)

    PAPERS[paper_id] = {"chunks": chunks, "vectorstore": vectorstore, "path": save_path}

    return {"paper_id": paper_id, "filename": file.filename, "num_chunks": len(chunks)}


def _get_paper(paper_id: str):
    paper = PAPERS.get(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="paper_id not found. Upload the PDF first.")
    return paper


@app.get("/analyze/{paper_id}")
def analyze(paper_id: str):
    paper = _get_paper(paper_id)
    chunks = paper["chunks"]

    return {
        "summary": rp.generate_summary(chunks),
        "key_contributions": rp.get_key_contributions(chunks),
        "limitations": rp.get_limitations(chunks),
        "future_work": rp.get_future_work(chunks),
    }


@app.get("/quiz/{paper_id}")
def quiz(paper_id: str, num_questions: int = 5):
    paper = _get_paper(paper_id)
    quiz_text = rp.generate_quiz(paper["chunks"], num_questions=num_questions)
    return {"quiz": quiz_text}


@app.post("/ask/{paper_id}")
def ask(paper_id: str, body: AskRequest):
    paper = _get_paper(paper_id)
    answer = rp.query_paper(paper["vectorstore"], body.question)
    return {"question": body.question, "answer": answer}


# Optional: serve the frontend directly from FastAPI at http://localhost:8000/
# so you don't need a separate frontend server.
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

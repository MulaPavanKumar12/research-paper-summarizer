"""
rag_pipeline.py
----------------
Handles:
  1. Loading a PDF and splitting it into chunks
  2. Embedding chunks with a Hugging Face sentence-transformer model
  3. Storing/searching those embeddings in a FAISS vector index
  4. Running a local Hugging Face text2text model (via LangChain) to produce:
       - Summary
       - Key contributions
       - Limitations
       - Future work
       - Quiz questions
"""

import os
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFacePipeline
from langchain.chains.summarize import load_summarize_chain
from langchain.prompts import PromptTemplate
from transformers import pipeline as hf_pipeline

load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "google/flan-t5-base")

# --- Load models once at import time (kept in memory for reuse across requests) ---
_embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

_generation_pipeline = hf_pipeline(
    "text2text-generation",
    model=LOCAL_LLM_MODEL,
    max_new_tokens=512,
)
_llm = HuggingFacePipeline(pipeline=_generation_pipeline)


def load_and_split_pdf(pdf_path: str):
    """Load a PDF and split it into overlapping text chunks."""
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
    )
    chunks = splitter.split_documents(pages)
    return chunks


def build_vectorstore(chunks):
    """Embed chunks and store them in a FAISS index."""
    vectorstore = FAISS.from_documents(chunks, _embeddings)
    return vectorstore


def _run_prompt(context: str, instruction: str) -> str:
    """Helper: feed a context + instruction into the local LLM."""
    template = PromptTemplate.from_template(
        "You are an expert research assistant. Read the paper excerpt below "
        "and follow the instruction exactly.\n\n"
        "Excerpt:\n{context}\n\n"
        "Instruction: {instruction}\n\nAnswer:"
    )
    prompt = template.format(context=context[:4000], instruction=instruction)
    result = _llm.invoke(prompt)
    return result.strip()


def generate_summary(chunks) -> str:
    """Summarize the whole paper using LangChain's map_reduce summarize chain."""
    chain = load_summarize_chain(_llm, chain_type="map_reduce")
    summary = chain.invoke(chunks)
    return summary["output_text"].strip()


def _combined_text(chunks, max_chars=6000) -> str:
    text = "\n".join(c.page_content for c in chunks)
    return text[:max_chars]


def get_key_contributions(chunks) -> str:
    context = _combined_text(chunks)
    return _run_prompt(
        context,
        "List the key contributions of this paper as short bullet points.",
    )


def get_limitations(chunks) -> str:
    context = _combined_text(chunks)
    return _run_prompt(
        context,
        "List the limitations or weaknesses the authors mention or that are "
        "evident from the paper, as short bullet points.",
    )


def get_future_work(chunks) -> str:
    context = _combined_text(chunks)
    return _run_prompt(
        context,
        "List the future work or open research directions suggested by this "
        "paper, as short bullet points.",
    )


def generate_quiz(chunks, num_questions: int = 5) -> str:
    context = _combined_text(chunks)
    return _run_prompt(
        context,
        f"Write {num_questions} multiple-choice quiz questions (with 4 options "
        "labeled A-D and the correct answer marked) testing understanding of "
        "this paper's key ideas.",
    )


def query_paper(vectorstore, question: str, k: int = 4) -> str:
    """Answer an arbitrary question about the paper using retrieved chunks."""
    docs = vectorstore.similarity_search(question, k=k)
    context = "\n".join(d.page_content for d in docs)
    return _run_prompt(context, question)

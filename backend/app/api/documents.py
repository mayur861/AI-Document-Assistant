
from fastapi import APIRouter, UploadFile, File, HTTPException
from pypdf import PdfReader
from docx import Document
from pathlib import Path
from pydantic import BaseModel
import shutil

from app.services.text_processing import split_text
from app.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding
)
from app.services.vector_store import (
    store_chunks,
    search_chunks,
    get_uploaded_documents,
    delete_document_chunks,
    document_exists
)
from app.services.llm_service import generate_answer


router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


# Request model
class SearchRequest(BaseModel):
    question: str


# Upload document
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    filename = Path(file.filename).name
    extension = Path(filename).suffix.lower()

    # Validate file extension
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are allowed"
        )

    # Prevent duplicate uploads
    if document_exists(filename):
        raise HTTPException(
            status_code=409,
            detail="This document has already been uploaded."
        )

    file_path = UPLOAD_DIR / filename

    try:
        # Save uploaded file
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract text
        if extension == ".pdf":
            reader = PdfReader(str(file_path))
            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif extension == ".docx":
            document = Document(str(file_path))
            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        else:
            text = file_path.read_text(encoding="utf-8")

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in document"
            )

        # Step 1: Split text into chunks
        chunks = split_text(text)

        # Step 2: Generate embeddings
        embeddings = generate_embeddings(chunks)

        # Step 3: Store chunks in ChromaDB
        stored_count = store_chunks(
            chunks,
            embeddings,
            filename
        )

        return {
            "filename": filename,
            "message": "Document uploaded and processed successfully",
            "characters": len(text),
            "total_chunks": len(chunks),
            "stored_chunks": stored_count,
            "text_preview": text[:500],
            "chunks_preview": chunks[:2]
        }

    except HTTPException:
        if file_path.exists():
            file_path.unlink()
        raise

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )


# Semantic search
@router.post("/search")
def search_document(request: SearchRequest):

    query_embedding = generate_query_embedding(
        request.question
    )

    results = search_chunks(
        query_embedding,
        top_k=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    return {
        "question": request.question,
        "results": [
            {
                "text": documents[i],
                "filename": metadatas[i]["filename"],
                "chunk_index": metadatas[i]["chunk_index"]
            }
            for i in range(len(documents))
        ]
    }


# Ask questions about documents
@router.post("/ask")
def ask_document(request: SearchRequest):

    query_embedding = generate_query_embedding(
        request.question
    )

    results = search_chunks(
        query_embedding,
        top_k=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    if not documents:
        return {
            "question": request.question,
            "answer": "No relevant information found.",
            "sources": []
        }

    context = "\n\n".join(documents)

    answer = generate_answer(
        request.question,
        context
    )

    sources = [
        {
            "filename": metadata["filename"],
            "chunk_index": metadata["chunk_index"]
        }
        for metadata in metadatas
    ]

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }


# List uploaded documents
@router.get("/list")
def list_documents():

    documents = get_uploaded_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }


# Delete document
@router.delete("/delete/{filename}")
def delete_document(filename: str):

    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    deleted_chunks = delete_document_chunks(filename)

    if deleted_chunks == 0:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = UPLOAD_DIR / filename

    if file_path.exists():
        file_path.unlink()

    return {
        "message": "Document deleted successfully.",
        "filename": filename,
        "deleted_chunks": deleted_chunks
    }

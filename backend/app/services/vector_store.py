import chromadb
from pathlib import Path
import uuid

# Persistent database location
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "data" / "vectorstore"

DB_PATH.mkdir(parents=True, exist_ok=True)

# Initialize ChromaDB
client = chromadb.PersistentClient(path=str(DB_PATH))

# Create collection
collection = client.get_or_create_collection(
    name="document_collection",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(chunks, embeddings, filename):
    ids = [str(uuid.uuid4()) for _ in chunks]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"filename": filename, "chunk_index": i}
            for i in range(len(chunks))
        ]
    )

    return len(ids)
def search_chunks(query_embedding, top_k=3):

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    return results


from collections import Counter


def get_uploaded_documents():

    results = collection.get(
        include=["metadatas"]
    )

    metadatas = results.get("metadatas") or []

    document_counts = Counter(
        metadata["filename"]
        for metadata in metadatas
        if metadata and metadata.get("filename")
    )

    documents = [
        {
            "filename": filename,
            "total_chunks": count
        }
        for filename, count in document_counts.items()
    ]

    return documents

def delete_document_chunks(filename):
    results = collection.get(
        where={"filename": filename},
        include=["metadatas"]
    )

    ids = results.get("ids", [])

    if not ids:
        return 0

    collection.delete(ids=ids)

    return len(ids)

def document_exists(filename):
    results = collection.get(
        where={"filename": filename},
        limit=1
    )

    return len(results.get("ids", [])) > 0

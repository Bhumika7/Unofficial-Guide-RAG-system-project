import os
import chromadb
from sentence_transformers import SentenceTransformer
from ingest import load_documents
from chunk import chunk_all_documents

DB_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
COLLECTION_NAME = "scsu_reviews"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def build_vector_store():
    print("Loading documents...")
    documents = load_documents()
    if not documents:
        print("No documents found in data/ folder.")
        return None

    print(f"\nChunking {len(documents)} documents...")
    chunks = chunk_all_documents(documents)
    print(f"Total chunks: {len(chunks)}")

    print(f"\nLoading embedding model ({EMBEDDING_MODEL})...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    print("\nEmbedding chunks...")
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, show_progress_bar=True)

    print("\nStoring in ChromaDB...")
    client = chromadb.PersistentClient(path=DB_DIR)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i: i + batch_size]
        batch_embeddings = embeddings[i: i + batch_size].tolist()
        collection.add(
            ids=[f"chunk_{i + j}" for j in range(len(batch))],
            embeddings=batch_embeddings,
            documents=[c["text"] for c in batch],
            metadatas=[{"source": c["source"], "chunk_index": c["chunk_index"]} for c in batch]
        )

    print(f"\nDone! {collection.count()} chunks stored in ChromaDB.")
    return collection


if __name__ == "__main__":
    build_vector_store()

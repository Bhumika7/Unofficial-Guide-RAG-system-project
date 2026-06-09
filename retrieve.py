import os
import chromadb
from sentence_transformers import SentenceTransformer

DB_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
COLLECTION_NAME = "scsu_reviews"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 5

_model = None
_collection = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def get_collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=DB_DIR)
        _collection = client.get_collection(COLLECTION_NAME)
    return _collection


def retrieve(query, top_k=TOP_K):
    model = get_model()
    collection = get_collection()
    query_embedding = model.encode([query])[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunks.append({
            "text": doc,
            "source": meta["source"],
            "chunk_index": meta["chunk_index"],
            "distance": round(dist, 4)
        })
    return chunks


if __name__ == "__main__":
    test_queries = [
        "What do students say about Matt Julius as a professor?",
        "Which professors at SCSU give useful feedback on exams?",
        "What is it like taking math classes at Saint Cloud State?",
    ]
    for query in test_queries:
        print(f"QUERY: {query}")
        for i, chunk in enumerate(retrieve(query), 1):
            print(f"  [{i}] {chunk['source']} | Distance: {chunk['distance']}")
            print(f"       {chunk['text'][:200]}...")
        print()

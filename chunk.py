from ingest import load_documents

CHUNK_SIZE = 400
OVERLAP = 60


def chunk_text(text, source, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []
    start = 0
    chunk_index = 0

    while start < len(text):
        end = start + chunk_size
        if end < len(text):
            search_window = text[max(start, end - 60): end]
            for delimiter in ["\n", ". ", "! ", "? "]:
                pos = search_window.rfind(delimiter)
                if pos != -1:
                    end = max(start, end - 60) + pos + len(delimiter)
                    break

        chunk_content = text[start:end].strip()
        if len(chunk_content) >= 30:
            chunks.append({
                "text": chunk_content,
                "source": source,
                "chunk_index": chunk_index
            })
            chunk_index += 1

        start = end - overlap
        if start >= end:
            break

    return chunks


def chunk_all_documents(documents):
    all_chunks = []
    for doc in documents:
        doc_chunks = chunk_text(doc["text"], doc["source"])
        all_chunks.extend(doc_chunks)
        print(f"  {doc['source']}: {len(doc_chunks)} chunks")
    return all_chunks


if __name__ == "__main__":
    import random
    documents = load_documents()
    chunks = chunk_all_documents(documents)
    print(f"\nTotal chunks: {len(chunks)}")
    samples = random.sample(chunks, min(5, len(chunks)))
    for i, chunk in enumerate(samples, 1):
        print(f"\n[Chunk {i}] Source: {chunk['source']}")
        print(chunk['text'])
        print("-" * 50)

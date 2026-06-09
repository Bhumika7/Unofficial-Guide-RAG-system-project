import os
from dotenv import load_dotenv
from groq import Groq
from retrieve import retrieve

load_dotenv()

GROQ_MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a helpful assistant for Saint Cloud State University students.
Answer questions using ONLY the information in the documents provided to you.

Rules:
1. Answer ONLY from the provided documents. Do not use your general knowledge.
2. Every answer must end with a "Sources:" line listing the document filename(s) used.
3. If the documents do not contain enough information, say exactly:
   "I don't have enough information in my documents to answer that question."
4. Quote or paraphrase directly from the documents when possible.
5. Keep answers concise and useful for a student."""


def format_context(chunks):
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(f"[Document {i} — Source: {chunk['source']}]\n{chunk['text']}")
    return "\n\n".join(parts)


def ask(question, top_k=5):
    chunks = retrieve(question, top_k=top_k)
    context = format_context(chunks)

    user_message = f"""Here are the relevant documents:

{context}

Question: {question}

Answer using ONLY the documents above. End your answer with a Sources: line."""

    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        temperature=0.2,
        max_tokens=512
    )

    answer_text = response.choices[0].message.content
    sources = list(dict.fromkeys(c["source"] for c in chunks))
    return {"answer": answer_text, "sources": sources, "chunks": chunks}


if __name__ == "__main__":
    result = ask("What do students say about Matt Julius as a professor?")
    print(result["answer"])
    print(f"\nSources: {result['sources']}")

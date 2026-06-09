import os
import re

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def load_documents(data_dir=DATA_DIR):
    documents = []
    for filename in os.listdir(data_dir):
        if not filename.endswith(".txt"):
            continue
        if filename == "HOW_TO_COLLECT_DATA.txt":
            continue
        filepath = os.path.join(data_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            raw_text = f.read()
        cleaned = clean_text(raw_text)
        if len(cleaned.strip()) == 0:
            print(f"  [WARN] {filename} is empty after cleaning — skipping.")
            continue
        documents.append({"source": filename, "text": cleaned})
        print(f"  [OK] Loaded {filename} ({len(cleaned)} chars)")
    return documents


def clean_text(text):
    text = text.replace("&amp;", "&").replace("&nbsp;", " ").replace("&quot;", '"')
    text = text.replace("&lt;", "<").replace("&gt;", ">").replace("&#39;", "'").replace("&apos;", "'")

    lines = text.splitlines()
    cleaned_lines = []
    skip_phrases = [
        "rate my professor", "helpful?", "share", "report",
        "read more", "show more", "load more", "sign in",
        "log in", "submit rating", "for credit", "attendance",
        "would take again", "level of difficulty",
    ]
    for line in lines:
        stripped = line.strip()
        if stripped == "":
            cleaned_lines.append("")
            continue
        if stripped.startswith("#"):
            continue
        if re.match(r'^[\d\s\.\*\-\/\|]+$', stripped):
            continue
        if any(phrase in stripped.lower() for phrase in skip_phrases):
            continue
        cleaned_lines.append(stripped)

    text = "\n".join(cleaned_lines)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


if __name__ == "__main__":
    print("Loading documents from data/ folder...")
    docs = load_documents()
    print(f"\nLoaded {len(docs)} documents.")
    if docs:
        print(f"\nSource: {docs[0]['source']}")
        print(docs[0]['text'][:500])

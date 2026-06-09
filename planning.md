# planning.md — SCSU Unofficial Guide

## Domain

**Saint Cloud State University — Professor and Course Reviews**

Official SCSU channels (the university website, course catalogs, and academic advising pages) tell you what courses exist and what they're about on paper. They don't tell you whether a professor's exams are curved, whether attending lecture actually matters, or whether a professor is approachable outside of class. That knowledge lives in student-to-student channels: Rate My Professors reviews, Niche student testimonials, and Unigo reviews. These sources are scattered, hard to search across at once, and entirely absent from official university materials. A RAG system makes this collective student knowledge searchable by natural language question.

---

## Documents

Ten source documents, all saved as `.txt` files in the `data/` folder:

| File | Source | Content |
|------|--------|---------|
| `rmp_matt_julius.txt` | https://www.ratemyprofessors.com/professor/170211 | Student reviews of Matt Julius (Biology) |
| `rmp_james_lange.txt` | https://www.ratemyprofessors.com/professor/1273063 | Student reviews of James Lange (Business Law) |
| `rmp_susan_haller.txt` | https://www.ratemyprofessors.com/professor/152110 | Student reviews of Susan Haller (Mathematics) |
| `rmp_john_harvey.txt` | https://www.ratemyprofessors.com/professor/462763 | Student reviews of John Harvey (History) |
| `rmp_jason_lindsey.txt` | https://www.ratemyprofessors.com/professor/464543 | Student reviews of Jason Lindsey |
| `rmp_serdar_sezen.txt` | https://www.ratemyprofessors.com/professor/1252536 | Student reviews of Serdar Sezen (Mechanical Engineering) |
| `rmp_maninder_singh.txt` | https://www.ratemyprofessors.com/professor/2539019 | Student reviews of Maninder Singh |
| `rmp_rachel_humphrey.txt` | https://www.ratemyprofessors.com/professor/2276010 | Student reviews of Rachel Humphrey |
| `niche_scsu_reviews.txt` | https://www.niche.com/colleges/st-cloud-state-university/reviews/ | General SCSU student reviews on Niche |
| `unigo_scsu_reviews.txt` | https://www.unigo.com/colleges/saint-cloud-state-university | General SCSU student reviews on Unigo |

---

## Chunking Strategy

**Chunk size:** 400 characters  
**Overlap:** 60 characters  
**Method:** Character-based splitting with sentence-boundary snapping (the splitter looks back up to 60 chars to find a `.`, `!`, `?`, or newline before cutting)

**Why these numbers:**  
Rate My Professors reviews are short — typically 1–4 sentences, 100–400 characters each. A 400-character chunk fits one full review or 2–3 short ones, which is exactly the unit of meaning we want to retrieve. If chunks were larger (e.g., 1,000 chars), one chunk would blend opinions about multiple professors or topics, diluting the signal for any one query. If chunks were smaller (e.g., 100 chars), individual sentences would lose context — "He curves the midterm" means nothing without knowing who "he" is.

The 60-character overlap ensures that a sentence split across a chunk boundary appears in full in at least one of the two chunks. Without overlap, a review that straddles a boundary would be cut in half and neither chunk would be fully retrievable.

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers`  
**Vector store:** ChromaDB (local, persistent)  
**Top-k:** 5 chunks per query  
**Similarity metric:** Cosine distance

**Why all-MiniLM-L6-v2:**  
It runs entirely locally (no API key, no rate limits, no cost), produces 384-dimensional embeddings, and handles short conversational text well. For a student review corpus that's entirely in English, it's a strong default.

**Production tradeoffs I'd consider:**  
- *Context length:* all-MiniLM-L6-v2 is capped at 256 tokens. For longer documents (e.g., housing guides or syllabi), `all-mpnet-base-v2` or OpenAI's `text-embedding-3-small` handles up to 8,192 tokens per chunk.  
- *Cost:* Local models like all-MiniLM are free to run but require compute. OpenAI embeddings cost ~$0.02/million tokens — cheap at scale but adds up for large corpora.  
- *Multilingual support:* If the corpus had reviews in Somali, Spanish, or other languages (realistic for a diverse campus like SCSU), `paraphrase-multilingual-MiniLM-L12-v2` would be a better choice.  
- *Latency:* Local models add 50–200ms per query on CPU. An API-based model adds network latency but offloads compute.

**Why top-k = 5:**  
With 5 chunks, the LLM gets ~2,000 characters of context — enough to synthesize across 3–5 different reviews. Fewer than 3 risks missing the relevant chunk entirely. More than 7 starts to dilute the context with loosely related material that can pull the answer off-target.

---

## Evaluation Plan

Five test questions with specific, verifiable expected answers:

| # | Question | Expected Answer |
|---|----------|----------------|
| 1 | What do students say about Matt Julius's teaching style? | Reviews describe him as supportive, knowledgeable, and always available to help. Students say he restored their faith in their career path. |
| 2 | What is James Lange's reputation among students? | Students call him the best professor at SCSU — full of jokes, helpful 24/7, and very approachable. |
| 3 | What do students say about taking math courses at SCSU with Susan Haller? | Students say Haller is the best MATH 112 professor at SCSU — she makes math more approachable for students who struggle with the subject. |
| 4 | What do students think about John Harvey's history classes? | Reviews are mixed: students who enjoy history find his lectures entertaining and passionate, but he assigns a lot of reading and attendance is essentially required to pass. |
| 5 | What are students' general impressions of the quality of professors at SCSU? | Reviews on Niche and Unigo describe professors as knowledgeable, accessible, and genuinely invested in student success — though some note communication issues and inconsistent responsiveness. |

---

## Anticipated Challenges

1. **Rate My Professors blocks scraping:** RMP uses JavaScript rendering, so automated scraping would require a headless browser. I'm avoiding this by manually copying review text into .txt files. Risk: the copied text may include some UI artifacts (button labels, star ratings) that need extra cleaning.

2. **Short chunks losing professor name context:** A review like "She curves every exam and is super helpful" is meaningless without the professor's name. If a document has 50 reviews and only the first paragraph says "Professor Haller," later chunks won't know whose review they contain. Mitigation: structure each .txt file so every review begins with the professor's name.

3. **Niche/Unigo reviews being too general:** Unlike RMP, these reviews talk about SCSU overall rather than specific professors. They may not retrieve well for professor-specific queries. I'll test this in the evaluation and document if general reviews dilute retrieval quality for specific questions.

---

## AI Tool Plan

| Pipeline component | What I'll give the AI | What I expect it to produce |
|---|---|---|
| `ingest.py` — document loading and cleaning | This planning.md (Documents + Chunking sections) + the raw file structure | A script that reads .txt files from data/, cleans HTML entities and UI junk, and returns a list of `{source, text}` dicts |
| `chunk.py` — chunking function | Chunking Strategy section + a sample document | A function that splits text into 400-char chunks with 60-char overlap, snapping to sentence boundaries |
| `embed.py` — ChromaDB setup | Retrieval Approach section + pipeline diagram | A script that embeds chunks with all-MiniLM-L6-v2 and stores them in ChromaDB with source metadata |
| `generate.py` — grounded generation | Retrieval Approach + grounding requirement + source attribution requirement | A function that formats retrieved chunks as context, calls Groq with a strict grounding system prompt, and returns answer + source list |
| `app.py` — Gradio interface | Milestone 5 requirements + generate.py API | A Gradio Blocks UI with a question input, answer output, and sources output |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        OFFLINE (run once)                       │
│                                                                 │
│  data/*.txt   →   ingest.py    →    chunk.py    →   embed.py   │
│  (raw text)      (load + clean)   (400-char      (all-MiniLM   │
│                                    chunks,        → ChromaDB)  │
│                                    60 overlap)                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      ONLINE (each query)                        │
│                                                                 │
│  User query  →  retrieve.py      →   generate.py  →  Answer   │
│               (embed query,          (Groq LLM,      + Sources │
│                ChromaDB top-5)        grounded                 │
│                                       system prompt)           │
└─────────────────────────────────────────────────────────────────┘

Tools per stage:
- Ingestion/Chunking: plain Python (os, re)
- Embedding: sentence-transformers (all-MiniLM-L6-v2)
- Vector Store: ChromaDB (local, persistent)
- Generation: Groq API (llama-3.3-70b-versatile)
- Interface: Gradio
```

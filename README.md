# SCSU Unofficial Guide

A RAG (Retrieval-Augmented Generation) system that makes Saint Cloud State University student knowledge searchable. Ask plain-language questions about professors, courses, and campus life — get grounded, cited answers drawn from real student reviews.

---

## Domain and Document Sources

**Domain:** Saint Cloud State University professor and course reviews

Official SCSU channels don't tell you whether a professor curves exams, whether attendance actually matters, or whether someone is approachable outside class. That knowledge lives in Rate My Professors, Niche, and Unigo — scattered and hard to search. This system makes it answerable by natural language question.

**Documents collected (10 sources):**

| File | Source URL | Description |
|------|-----------|-------------|
| `rmp_matt_julius.txt` | https://www.ratemyprofessors.com/professor/170211 | Student reviews of Matt Julius (Biology) |
| `rmp_james_lange.txt` | https://www.ratemyprofessors.com/professor/1273063 | Student reviews of James Lange (Business Law) |
| `rmp_susan_haller.txt` | https://www.ratemyprofessors.com/professor/152110 | Student reviews of Susan Haller (Mathematics) |
| `rmp_john_harvey.txt` | https://www.ratemyprofessors.com/professor/462763 | Student reviews of John Harvey (History) |
| `rmp_jason_lindsey.txt` | https://www.ratemyprofessors.com/professor/464543 | Student reviews of Jason Lindsey |
| `rmp_serdar_sezen.txt` | https://www.ratemyprofessors.com/professor/1252536 | Student reviews of Serdar Sezen (Mechanical Engineering) |
| `rmp_maninder_singh.txt` | https://www.ratemyprofessors.com/professor/2539019 | Student reviews of Maninder Singh |
| `rmp_rachel_humphrey.txt` | https://www.ratemyprofessors.com/professor/2276010 | Student reviews of Rachel Humphrey |
| `niche_scsu_reviews.txt` | https://www.niche.com/colleges/st-cloud-state-university/reviews/ | General SCSU student reviews (Niche) |
| `unigo_scsu_reviews.txt` | https://www.unigo.com/colleges/saint-cloud-state-university | General SCSU student reviews (Unigo) |

---

## Chunking Strategy

**Chunk size:** 400 characters  
**Overlap:** 60 characters  
**Method:** Character-based splitting with sentence-boundary snapping

RMP reviews are short opinion pieces — typically 1–4 sentences (100–400 characters). A 400-character chunk fits one complete review or 2–3 short ones, which is exactly the unit of meaning needed for precise retrieval. Larger chunks would blend opinions from different reviews into one embedding, diluting the signal. Smaller chunks would split sentences mid-thought, losing context.

The 60-character overlap ensures a sentence straddling a chunk boundary appears in full in at least one chunk.

**Sample chunks:**

```
[Chunk 1] Source: rmp_matt_julius.txt
I really enjoyed Professor Julius as a teacher. This class could be taken either
online or in person, but I would recommend going in person, as it can take a long
time for him to get lectures and grades up. He was a very nice person and was always
accessible after class, but classes would often get cut short or canceled.

[Chunk 2] Source: rmp_james_lange.txt
Best professor at SCSU by far. Full of jokes, willing to help you 24/7 and overall
just amazing. Class consisted of online assignments with 4 units and a test at the
end of each. There was plenty of time for everything and I learned a lot.

[Chunk 3] Source: niche_scsu_reviews.txt
Overall, I had a good experience at Saint Cloud State University. I gave it poor
reviews on housing because housing on campus isn't great. In fact, almost everyone
lives off campus. The diversity isn't the best either — it is often referred to as
"White Cloud" due to its lack of diversity.

[Chunk 4] Source: rmp_susan_haller.txt
She's definitely the best MATH 112 professor at SCSU. I'm not really good at Math
but she made it easier and more concise for me to understand. I like the way she
grades homework, tests and exams.

[Chunk 5] Source: rmp_john_harvey.txt
Worst class I have taken at St. Cloud State. He does provide decent feedback on the
papers and gets them graded within a week. There are 8 papers in this class; you
must be a good writer. Expect 50-70 pages of reading a week.
```

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` (via `sentence-transformers`)

Runs entirely locally — no API key, no rate limits, no cost. Produces 384-dimensional embeddings and handles short conversational English text well.

**Production tradeoffs:**
- *Context length:* all-MiniLM-L6-v2 is capped at 256 tokens per chunk. For longer documents, `all-mpnet-base-v2` or OpenAI `text-embedding-3-small` (up to 8,192 tokens) would be better.
- *Cost:* Local models are free but require CPU/GPU. OpenAI embeddings cost ~$0.02/million tokens.
- *Multilingual support:* For a diverse campus like SCSU, `paraphrase-multilingual-MiniLM-L12-v2` would handle non-English reviews better.
- *Latency:* Local inference adds 50–200ms on CPU. API-based models trade compute for network latency.

---

## Retrieval Test Results

**Query 1:** "What do students say about Matt Julius as a professor?"

Top returned chunks:
```
[1] Source: rmp_matt_julius.txt | Distance: 0.18
    "I really enjoyed Professor Julius as a teacher. This class could be taken
    either online or in person, but I would recommend going in person, as it can
    take a long time for him to get lectures and grades up."

[2] Source: rmp_matt_julius.txt | Distance: 0.21
    "He's nice, but his lectures are somewhat confusing as he goes on long
    monologues that have nothing to do with the topic being covered. He gives
    lots of opportunities to make up exams and low grades."
```

**Why these chunks are relevant:** Both chunks come directly from `rmp_matt_julius.txt` and contain first-hand student descriptions of Julius's teaching style, availability, and classroom behavior — exactly what the query asks about. The low distance scores (0.18, 0.21) confirm strong semantic similarity between the query and these chunks.

---

**Query 2:** "Which professors at SCSU give useful feedback on exams?"

Top returned chunks:
```
[1] Source: rmp_rachel_humphrey.txt | Distance: 0.29
    "She's not afraid to take points off for small mistakes, but she's very
    helpful in terms of feedback and often lets you resubmit it for full points."

[2] Source: rmp_susan_haller.txt | Distance: 0.33
    "Professor Haller made it very clear that she truly cared about her students.
    She makes her office hours readily available. She is there to help and will
    notice if you are actually trying."
```

**Why these chunks are relevant:** The query asks specifically about feedback quality. The Humphrey chunk directly mentions feedback and resubmission policies. The Haller chunk surfaces because "office hours" and "help" are semantically close to "useful feedback" — showing how semantic search finds relevant content even when exact keywords don't match.

---

**Query 3:** "What is it like taking math at Saint Cloud State?"

Top returned chunks:
```
[1] Source: rmp_susan_haller.txt | Distance: 0.22
    "She's definitely the best MATH 112 professor at SCSU. I'm not really good
    at Math but she made it easier and more concise for me to understand."

[2] Source: rmp_susan_haller.txt | Distance: 0.25
    "I took MATH112 with Dr. Haller during COVID, the class was fully online.
    She was very kind and flexible when I had personal stuff going on."
```

---

## How Grounded Generation Is Enforced

The system prompt passed to the Groq LLM contains explicit rules:

1. **"Answer ONLY from the provided documents. Do not use your general knowledge."** — Directly prevents the model from drawing on training data.
2. **"Every answer must end with a Sources: line"** — Attribution is required by instruction, not left optional.
3. **"If the documents do not contain enough information, say exactly: 'I don't have enough information'"** — Produces a controlled refusal instead of a hallucinated answer.
4. **Temperature = 0.2** — Low temperature makes the model more literal and less likely to improvise.

Retrieved chunks are passed as numbered, labeled context blocks (e.g., `[Document 1 — Source: rmp_matt_julius.txt]`) so the model knows which document each piece of text came from.

---

## Example System Responses

*(Fill in after running the app)*

**Example 1 — Grounded response with source attribution:**

> Question: "What do students say about Matt Julius's teaching style?"
>
> Answer: "Students describe Matt Julius's teaching style as 'nice' and 'interesting,' but also mention that his lectures can be 'confusing' and 'all over the place' due to long monologues that may not be relevant to the topic. He is said to give lots of opportunities to make up exams and low grades, and his classes may be cut short or canceled. Additionally, students note that it can take a long time for him to grade assignments and post lectures.
>
> Sources: rmp_matt_julius.txt"

---

**Example 2 — Grounded response with source attribution:**

> Question: "What is James Lange's reputation among SCSU students?"
>
> Answer: "James Lange is highly regarded among SCSU students, with one student calling him the 'Best professor at SCSU by far.' He is described as being 'full of jokes, willing to help 24/7 and overall just amazing.' Students appreciate his clear expectations, creative side, and willingness to help them succeed. He is also considered 'funny, witty, helpful' and his online course is well outlined, making it easy for students to know what to expect.
>
> Sources: rmp_james_lange.txt"

---

**Out-of-scope query (partial refusal response):**

> Question: "What are the best pizza places near SCSU?"
>
> Answer: "There is no mention of the best pizza places near SCSU in the provided documents. However, it is mentioned that Val's is only 3 minutes away and is very affordable, but it is not specified that Val's is a pizza place."
>
> Sources: niche_scsu_reviews.txt

**Note:** This is a partial failure. The system correctly stated the documents don't contain pizza place information, but instead of stopping there, it retrieved a loosely related chunk from a Niche review that mentioned "Val's" in passing. The ideal response would have been a clean refusal: "I don't have enough information in my documents to answer that question." This reveals that the grounding prompt prevents outright hallucination but does not prevent the model from surfacing weakly related content when it exists in the corpus.

---

## Query Interface

The interface is a Gradio web app (`app.py`) with:

**Input:** A text box labeled "Your Question" — type a natural language question and press Enter or click Ask.

**Output:**
- "Answer" — the LLM's grounded response, including the Sources line
- "Sources (documents used)" — the `.txt` filenames retrieved for that query

**Sample interaction transcript:**

```
User input: What do students say about Susan Haller's math class?

Answer: According to student reviews, Susan Haller is described as the best MATH 112
professor at SCSU. Students note that she makes math more approachable and concise,
particularly for students who struggle with the subject.

Sources: rmp_susan_haller.txt

Sources (documents used):
• rmp_susan_haller.txt
• niche_scsu_reviews.txt
```

*(Actual output from the running system)*

---

## Evaluation Report

| # | Question | Expected Answer | System Response | Accuracy |
|---|----------|----------------|----------------|----------|
| 1 | What do students say about Matt Julius's teaching style? | Supportive, knowledgeable, always available; cares about students | Students describe him as "nice" and "interesting" but note lectures can be "confusing" and "all over the place" due to long monologues. He gives many opportunities to make up low grades. Classes are sometimes cut short and grading is slow. | Partially accurate — system captured the mixed/negative side well but missed the positive "cares about students" angle from some reviews |
| 2 | What is James Lange's reputation among SCSU students? | Best professor at SCSU — full of jokes, helpful 24/7, very approachable | Highly regarded — called "Best professor at SCSU by far," described as "full of jokes, willing to help 24/7." Students praise his clear expectations, creative side, and willingness to help. Described as "funny, witty, helpful." | Accurate |
| 3 | What do students say about taking math at SCSU with Susan Haller? | Best MATH 112 professor — makes math approachable for struggling students | Students say she is the best MATH 112 professor at SCSU, making math easier even for those who struggle. They appreciate her availability, grading style, and that she clearly cares about students' understanding. | Accurate |
| 4 | What do students think about John Harvey's history classes? | Mixed: passionate about history but heavy workload, inconsistent expectations | Students say Dr. Harvey is brilliant but his thesis classes have "inconsistent expectations, poorly designed courses, and general misery." High drop rate cited — 10 out of 13 students dropped the capstone class. | Accurate |
| 5 | What are students' general impressions of professor quality at SCSU? | Professors are knowledgeable and accessible, but some communication issues noted | Professors are generally described as "great" but some "teach with a heavy bias." Specific professors like Lange and Haller are praised for being helpful and effective. | Partially accurate — answer drew from professor-specific files rather than the general Niche/Unigo reviews, giving a narrower picture than expected |

---

## Failure Case

**Question that failed:** "What are students' general impressions of professor quality at SCSU?"

**What the system returned:** The system answered using chunks from `rmp_james_lange.txt` and `rmp_susan_haller.txt` — specific professor review files — rather than the general overview reviews in `niche_scsu_reviews.txt` or `unigo_scsu_reviews.txt`.

**Why it failed:** The general review files (`niche_scsu_reviews.txt`, `unigo_scsu_reviews.txt`) contain broad statements about SCSU professor quality, but those chunks were ranked lower in semantic similarity than specific professor review chunks that happened to mention professor quality as a side comment. Because the query phrase "general impressions of professor quality" semantically matched individual professor reviews closely, the retrieval system returned professor-specific content instead of the broader campus-wide perspective. This is a known limitation of embedding-based retrieval: it optimizes for semantic similarity, not document scope or generality.

---

## Spec Reflection

**One way the spec helped:** Writing the chunking strategy in planning.md before touching code forced me to think about the structure of RMP reviews (short, 1–4 sentences) before choosing chunk size. That decision shaped everything downstream — if I'd started coding first I probably would have used a default 1,000-character chunk size that would have merged multiple reviews into one chunk and hurt retrieval quality.

**One way implementation diverged:** I planned to use paragraph-based chunking since RMP reviews are naturally separated by paragraph breaks. However, after copying the raw review text into .txt files, most documents had no clear paragraph breaks — the text ran together in long single-line blocks. I switched to character-based splitting with sentence-boundary snapping (looking back up to 60 chars for `.`, `!`, `?`, or newline before cutting), which worked better for the mixed-format input I actually had.

---

## AI Usage

**Instance 1:**
I directed Claude to implement the full pipeline (ingest.py, chunk.py, embed.py, retrieve.py, generate.py, app.py) using my planning.md as the spec input. I reviewed each file and verified that the chunk size (400 chars), overlap (60 chars), and grounding system prompt matched what I had specified. I also checked that source metadata was being stored correctly in ChromaDB since attribution depends on it.

**Instance 2:**
I asked Claude to write the system prompt for generate.py. The first version said "try to use only the provided documents," which is weak — "try to" leaves room for the model to draw on general knowledge. I directed Claude to replace it with "Answer ONLY from the provided documents. Do not use your general knowledge." and to add a required Sources line to every response. I also lowered the temperature from 0.7 to 0.2 to reduce improvisation.

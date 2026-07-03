# Company Knowledge Assistant (RAG)

A Retrieval-Augmented Generation (RAG) application built with **FastAPI**, **LangChain**, **PostgreSQL + pgvector**, and **OpenAI**. The system indexes company documentation, retrieves relevant context using vector search, and generates accurate answers grounded in internal knowledge.

The project also includes an automated evaluation pipeline using **RAGAS** to measure retrieval and generation quality.

---

## Features

* Retrieval-Augmented Generation (RAG)
* FastAPI REST API
* Vector search with PostgreSQL and pgvector
* HNSW approximate nearest neighbor indexing
* Automatic document ingestion
* Markdown, PDF, DOCX, and TXT support
* Semantic document chunking
* Metadata-based document categorization
* Asynchronous processing
* RAG quality evaluation using RAGAS

---

## Technologies

* Python
* FastAPI
* LangChain
* OpenAI GPT-4o Mini
* PostgreSQL
* pgvector
* LangChain PostgreSQL
* RAGAS
* asyncio

---

## Project Architecture

```text
                     Documents
      (.pdf .docx .md .txt)
              │
              ▼
      Document Loaders
              │
              ▼
      Text Chunking
              │
              ▼
     OpenAI Embeddings
              │
              ▼
 PostgreSQL + pgvector
      (HNSW Index)
              │
              ▼
      Vector Retrieval
              │
              ▼
      GPT-4o Mini (RAG)
              │
              ▼
        Generated Answer
```

---


## API Endpoints

### Start Document Ingestion

```http
POST /ingest
```

Starts an asynchronous indexing process.

Response

```json
{
  "ok": true,
  "message": "Ingestion started"
}
```

---

### Check Ingestion Status

```http
GET /ingest/status
```

Returns:

* current status
* start time
* completion time
* ingestion statistics
* possible errors

---

### Ask a Question

```http
POST /ask
```

Request

```json
{
    "question": "How do I configure VPN access?"
}
```

Response

```json
{
    "answer": "...",
    "sources": [...],
    "contexts": [...]
}
```

---

## Document Ingestion Pipeline

Supported document formats:

* Markdown (.md)
* PDF
* DOCX
* TXT

The ingestion pipeline:

1. Loads documents.
2. Detects document category.
3. Splits documents into semantic chunks.
4. Generates embeddings.
5. Stores vectors in PostgreSQL.
6. Creates an HNSW vector index.

---

## Vector Database

The project stores embeddings inside PostgreSQL using the **pgvector** extension.

Schema:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE langchain_pg_embedding (
    langchain_id UUID PRIMARY KEY,
    content TEXT,
    embedding VECTOR(1536),
    langchain_metadata JSONB,
    category TEXT
);
```

Approximate nearest neighbor search is accelerated using an **HNSW index** with cosine distance.

---

## Retrieval-Augmented Generation

The question-answering workflow consists of:

1. User submits a question.
2. Relevant document chunks are retrieved from the vector database.
3. Retrieved context is passed to the language model.
4. GPT generates a grounded response.
5. Sources and retrieved contexts are returned alongside the answer.

---

## Evaluation with RAGAS

The project includes an automated evaluation pipeline using **RAGAS**.

Metrics:

* Faithfulness
* Answer Relevancy
* Context Precision
* Context Recall

Evaluation is performed against a predefined dataset of questions and reference answers.

Run:

```bash
python evaluate_rag.py
```

The evaluation prints:

* per-question scores
* average metric values
* overall retrieval quality

---

## Running the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Start PostgreSQL with the **pgvector** extension enabled.

Configure the required environment variables, including your OpenAI API key and PostgreSQL connection settings.

Run the API:

```bash
uvicorn app.api:app --reload
```

Open:

```text
http://localhost:8000
```
## Questions
```
Policy
1. What is the daily meal reimbursement limit for employees traveling
internationally?
timeframe?
2. How should employees submit their expense receipts, and within what
3. Which department is responsible for owning and reviewing the Expense
Policy?
4. How many PTO days are full-time employees entitled to in a calendar
year?
5. What is the maximum number of PTO days that can be carried forward to the
next year?
Announcements
1. Which major tech company completed a $72 billion acquisition of
CloudZen in 2024? ￼
AI adoption? ￼
2. What sectors drove strong revenue growth in Q1 2025, particularly due to
3. How much did clean energy M&A deals account for globally in 2024? ￼
Faqs
1. According to the Travel FAQ, how many days in advance should
international travel be booked? ￼
2. What is the daily per diem allowance for food during domestic business
trips? ￼
Guides
1. What are the key DNS records (MX, SPF, DKIM, DMARC) required for proper
business email configuration? ￼
2. What is the difference between a Scrum board and a Kanban board in Jira?
3.What authentication method must employees enable when setting up their VPN for
secure access?
Handbooks
1. What is the standard probation period for new employees as per the
handbook? ￼
whistleblowing policy? ￼
hours? ￼
2. Which department should employees contact to report concerns under the
3. How many hours per day and days per week constitute standard working
Unrelated
1. What should employees do if they are unable to connect to the VPN
outside office hours?
2.How many stock options are employees granted upon completing 5 years of
service?
3.What is the company’s official carbon neutrality target year?
4.Which streaming platfor
```

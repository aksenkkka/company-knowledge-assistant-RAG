  CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS langchain_pg_embedding (
    langchain_id UUID PRIMARY KEY,
    content TEXT,
    embedding VECTOR(384),
    langchain_metadata JSONB
);
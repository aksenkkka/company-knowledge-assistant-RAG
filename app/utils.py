import os
from langchain_openai import OpenAIEmbeddings
from langchain_postgres.v2.engine import PGEngine
from langchain_postgres.v2.async_vectorstore import AsyncPGVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings

PG_CONN_STR = os.getenv("DATABASE_URL")

PG_ENGINE=PGEngine.from_connection_string(PG_CONN_STR)

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

async def get_vector_store()->AsyncPGVectorStore:
    return await AsyncPGVectorStore.create(
        engine=PG_ENGINE,
        embedding_service=embeddings,
        table_name='langchain_pg_embedding',)



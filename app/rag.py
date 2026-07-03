from typing import List, Tuple
import os

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.docstore.document import Document

from langchain_core .globals import set_llm_cache
from langchain_redis import RedisSemanticCache
from langchain_community.llms import Ollama

from .utils import get_vector_store

from langchain_cohere import CohereRerank
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_cohere import CohereRerank

import asyncio

SYSTEM = """You are a grounded company knowledge assistant.
Always base answers strictly on the provided context.
If the answer isn't present, reply with "I don't know."
Respond concisely and clearly.
"""

PROMPT = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("user",
     "Question:\n{input}\n\n"
     "Context:\n{context}\n\n"
     "Rule: Prefer the most recent policy by effective date.")
])

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
_embeddings = None

def get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )
    return _embeddings

set_llm_cache(
    RedisSemanticCache(
        redis_url=REDIS_URL,
        embeddings=get_embeddings(),
        distance_threshold=0.98
    ),
)
import asyncio

async def answer_with_docs_async(question: str):
    store = await get_vector_store()

    compressor = CohereRerank(model="rerank-english-v3.0")

    retriever = ContextualCompressionRetriever(
        base_retriever=store.as_retriever(search_kwargs={"k": 5}),
        base_compressor=compressor
    )
    # 🔥 FIX HERE
    docs = await retriever.ainvoke(question)
    docs = list(docs)  # нормализация
    print("RERANK INPUT:", docs)
    print("DOCS:", [d.metadata.get("source") for d in docs])

    context = "\n\n".join(d.page_content for d in docs)

    llm = Ollama(
        model="llama3",
        base_url="http://host.docker.internal:11434"
    )

    prompt = PROMPT.format(
        input=question,
        context=context
    )

    answer = await llm.ainvoke(prompt)

    return answer, docs
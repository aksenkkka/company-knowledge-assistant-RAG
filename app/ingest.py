from __future__ import annotations
import os, glob, uuid, asyncio, traceback
from typing import Iterable, List, Dict, Any
from pathlib import Path
from langchain_classic.docstore.document import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import UnstructuredMarkdownLoader, PyMuPDFLoader, UnstructuredWordDocumentLoader,TextLoader
from .utils import get_vector_store
from langchain_postgres.v2.indexes import HNSWIndex, DistanceStrategy
from hashlib import md5


DATA_DIR = os.getenv("DATA_DIR", "data")

def _load_docs(base: str = DATA_DIR) -> List[Document]:
    docs: List[Document] = []
    for path in glob.glob(os.path.join(base, "**", "*"), recursive=True):
        if os.path.isdir(path) or os.path.basename(path).startswith("."):
            continue
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext == '.md':
                for d in UnstructuredMarkdownLoader(path).load():
                    docs.append(d)
            elif ext == '.pdf':
                for d in PyMuPDFLoader(path).load():
                    docs.append(d)
            elif ext == '.docx':
                for d in UnstructuredMarkdownLoader(path).load():
                    docs.append(d)
            elif ext == '.txt':
                for d in TextLoader(path).load():
                    docs.append(d)
        except Exception:
            print(f"INGEST ERROR: failed to load {path}")
            traceback.print_exc()

    return docs
        
def make_id(doc):
    return md5(
        (doc.page_content + doc.metadata.get("source", "")).encode()
    ).hexdigest()

def _chunk(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap = 120,
    )
    try:
        return splitter.split_documents(docs)
    except Exception:
        print(f"INGEST ERROR: chunking failed")
        traceback.print_exc()
        raise

async def _create_index(store):
    index = HNSWIndex(
        name="hnsw_index",
        distance_strategy=DistanceStrategy.COSINE_DISTANCE,
        m=16,
        ef_construction=64,
    )
    try:
        await store.aapply_vector_index(index, concurrently=True)
        print("index success")
    except Exception as e:
        if "already exists" in str(e):
            print("Index already exists, skipping")
        else:
            raise

async def run_ingest_async() -> dict:
   docs = _load_docs()
   chunks = _chunk(docs)
   seen = set()
   unique_chunks = []

   for c in chunks:
       key = c.page_content
       if key in seen:
           continue
       seen.add(key)
       unique_chunks.append(c)

   chunks = unique_chunks
   for chunk in chunks:
       chunk.metadata["id"] = make_id(chunk)
   store = await get_vector_store()
   await store.aadd_documents(chunks, ids=[c.metadata["id"] for c in chunks])
   store = await get_vector_store()
   await store.adelete_collection()
   print(f"INGEST: {len(docs)} docs, {len(chunks)} chunks")
   await _create_index(store)
   return {'documents': len(docs), 'chunks': len(chunks)}


"""Manages the ChromaDB vector store collection, embeddings indexing, and persistence."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings

from app.kb.schema import Chunk

CHROMA_DIR = str(Path("data/chroma_db").resolve())
COLLECTION_NAME = "kb_chunks"

_client: chromadb.PersistentClient | None = None
_collection: chromadb.Collection | None = None


def _get_collection() -> chromadb.Collection:
    """Return the ChromaDB collection, creating it if necessary."""
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(
            path=CHROMA_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
        _collection = _client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def _drop_none(d: Dict[str, Any]) -> Dict[str, Any]:
    """Return a copy of *d* with all None values removed (ChromaDB rejects them)."""
    return {k: v for k, v in d.items() if v is not None}


def upsert_chunks(chunks: List[Chunk]) -> None:
    """Upsert a list of Chunk objects into the ChromaDB collection.

    Uses the pre-computed embeddings supplied by the caller via the
    ``embeddings`` parameter.  Call ``embed_documents`` first and pass the
    result here.

    Args:
        chunks: Validated Chunk objects to index.
        embeddings: Parallel list of float vectors, one per chunk.
    """
    raise NotImplementedError(
        "Use upsert_chunks_with_embeddings; "
        "this signature is kept for compatibility."
    )


def upsert_chunks_with_embeddings(
    chunks: List[Chunk],
    embeddings: List[List[float]],
) -> None:
    """Upsert chunks together with their pre-computed embeddings.

    Args:
        chunks: Validated Chunk objects.
        embeddings: Parallel list of float vectors from embed_documents().
    """
    collection = _get_collection()
    ids = [c.chunk_id for c in chunks]
    documents = [c.text for c in chunks]
    metadatas = [_drop_none(c.metadata.model_dump()) for c in chunks]
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )


def query(
    query_embedding: List[float],
    k: int = 5,
    where: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Query the collection for the *k* nearest chunks.

    Args:
        query_embedding: Float vector produced by embed_query().
        k: Number of results to return.
        where: Optional ChromaDB metadata filter dict.

    Returns:
        Dict with keys ``ids``, ``documents``, ``metadatas``, ``distances``.
    """
    collection = _get_collection()
    kwargs: Dict[str, Any] = {
        "query_embeddings": [query_embedding],
        "n_results": k,
        "include": ["documents", "metadatas", "distances"],
    }
    if where:
        kwargs["where"] = where
    result = collection.query(**kwargs)
    return {
        "ids": result["ids"][0],
        "documents": result["documents"][0],
        "metadatas": result["metadatas"][0],
        "distances": result["distances"][0],
    }


def collection_count() -> int:
    """Return the number of documents currently in the collection."""
    return _get_collection().count()

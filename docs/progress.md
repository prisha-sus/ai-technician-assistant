# Ingestion & Knowledge Base Progress

## 1. Done
- Defined knowledge base data models using Pydantic v2 in [`app/kb/schema.py`](file:///d:/Advit/ERI/ai-technician-assistant/app/kb/schema.py) (`Chunk`, `ChunkMetadata`, with scalar fields including `dtc_code` and `related_telemetry`).
- Documented chunk metadata schema and scalar field specifications in [`docs/chunk_schema.md`](file:///d:/Advit/ERI/ai-technician-assistant/docs/chunk_schema.md).
- Implemented PDF parsing via PyMuPDF in [`app/kb/ingestion/parse.py`](file:///d:/Advit/ERI/ai-technician-assistant/app/kb/ingestion/parse.py).
- Implemented cleaning, header/footer removal, and diagram filtering in [`app/kb/ingestion/clean.py`](file:///d:/Advit/ERI/ai-technician-assistant/app/kb/ingestion/clean.py).
- Implemented section-aware chunking pipeline in [`app/kb/ingestion/chunk.py`](file:///d:/Advit/ERI/ai-technician-assistant/app/kb/ingestion/chunk.py) with explicit heading override maps (`SECTION_METADATA_MAP` and `SECTION_PAGE_OVERRIDE_MAP`).
- Created synthetic DTC catalog in [`data/dtc/dtc_mock.json`](file:///d:/Advit/ERI/ai-technician-assistant/data/dtc/dtc_mock.json) (23 codes across standard OBD-II and custom `ELE-` series).
- Implemented DTC ingestion loader in [`app/kb/ingestion/dtc_loader.py`](file:///d:/Advit/ERI/ai-technician-assistant/app/kb/ingestion/dtc_loader.py) generating validated `Chunk` instances.
- Updated pipeline runner [`app/kb/ingestion/run.py`](file:///d:/Advit/ERI/ai-technician-assistant/app/kb/ingestion/run.py) to unify PDF and DTC ingestion with deduplication into `data/processed/chunks.jsonl` (94 total chunks).

## 2. In Progress
- Vector database integration: embedding generation and ChromaDB indexing (`app/kb/vectorstore/embed.py`, `app/kb/vectorstore/chroma_store.py`).

## 3. Remaining
- Implement vector embedding pipeline (`app/kb/vectorstore/embed.py`).
- Implement ChromaDB persistent store integration (`app/kb/vectorstore/chroma_store.py`).
- Retrieval module: hybrid/semantic search implementation (`app/kb/retrieval/search.py`).
- Retrieval evaluations with test queries (`tests/kb/retrieval_queries.json`).

## 4. Known Issues
- None currently identified in PDF extraction, DTC generation, or chunk schema validation.

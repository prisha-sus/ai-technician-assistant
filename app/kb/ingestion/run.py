"""Orchestrates the end-to-end ingestion pipeline from PDF to processed chunks."""

import json
import sys
from pathlib import Path
from collections import Counter
from typing import List

# Ensure UTF-8 output encoding for Windows consoles with ligature characters
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


from app.kb.ingestion.parse import parse_pdf
from app.kb.ingestion.clean import clean_pages
from app.kb.ingestion.chunk import chunk_pages
from app.kb.schema import Chunk


def run_ingestion(
    input_pdf: str = "data/raw/2025-450S-QSG.pdf",
    output_jsonl: str = "data/processed/chunks.jsonl",
) -> List[Chunk]:
    """Executes the parse -> clean -> chunk pipeline and persists chunks to JSONL.

    Args:
        input_pdf: Path to the raw source PDF manual.
        output_jsonl: Path to the destination JSONL file.

    Returns:
        List of generated Chunk objects.
    """
    pdf_path = Path(input_pdf)
    out_path = Path(output_jsonl)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] Parsing PDF: {pdf_path}...")
    raw_pages = parse_pdf(pdf_path)
    print(f"      Extracted {len(raw_pages)} pages from document.")

    print("[2/4] Cleaning text and filtering diagram pages...")
    cleaned = clean_pages(raw_pages, min_chars=120, min_words=20)
    print(f"      Retained {len(cleaned)} content pages (skipped {len(raw_pages) - len(cleaned)} sparse/diagram pages).")

    print("[3/4] Performing section-aware semantic chunking...")
    chunks = chunk_pages(
        cleaned,
        source_path=input_pdf.replace("\\", "/"),
        vehicle_model="Ather 450S",
        doc_type="owner_manual",
        data_origin="real",
        chunk_size=500,
        chunk_overlap=50,
    )
    print(f"      Generated {len(chunks)} total semantic chunks.")

    print(f"[4/4] Writing chunks to {out_path}...")
    with open(out_path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk.model_dump(), ensure_ascii=False) + "\n")
    print("      Persistence complete.")

    # Statistics reporting
    total_chunks = len(chunks)
    total_chars = sum(len(c.text) for c in chunks)
    avg_length = total_chars / total_chunks if total_chunks else 0

    subsystem_counts = Counter(c.metadata.subsystem for c in chunks)
    content_type_counts = Counter(c.metadata.content_type for c in chunks)
    pro_only_counts = Counter(c.metadata.pro_only for c in chunks)

    print("\n" + "=" * 55)
    print("           INGESTION PIPELINE STATISTICS")
    print("=" * 55)
    print(f"Total Chunks Generated : {total_chunks}")
    print(f"Average Chunk Length   : {avg_length:.1f} characters")
    print("-" * 55)
    print("Breakdown by Subsystem:")
    for sub, count in sorted(subsystem_counts.items(), key=lambda x: -x[1]):
        print(f"  - {sub:<15}: {count}")
    print("-" * 55)
    print("Breakdown by Content Type:")
    for ctype, count in sorted(content_type_counts.items(), key=lambda x: -x[1]):
        print(f"  - {ctype:<15}: {count}")
    print("-" * 55)
    print(f"Pro-Only Chunks        : {pro_only_counts.get(True, 0)} (Standard: {pro_only_counts.get(False, 0)})")
    print("=" * 55)

    print("\n" + "=" * 55)
    print("                  5 SAMPLE CHUNKS")
    print("=" * 55)
    for i, sample in enumerate(chunks[:5], 1):
        print(f"\n--- Sample {i} [{sample.chunk_id}] ---")
        print(json.dumps(sample.model_dump(), indent=2, ensure_ascii=False))
    print("=" * 55 + "\n")

    return chunks


if __name__ == "__main__":
    run_ingestion()

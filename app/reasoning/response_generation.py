"""Generate grounded technician responses from diagnostic context using Ollama."""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any, Protocol

DEFAULT_MODEL = "llama3.1:8b"
SYNTHETIC_LABEL = "SIMULATED/DEMO DATA — NOT OFFICIAL DOCUMENTATION"

SYSTEM_PROMPT = f"""You are an AI technician assistant.
Use only the supplied diagnostic context as evidence. Do not invent vehicle
specifications, thresholds, causes, procedures, or repair steps. If the context
does not support an answer, say so.

Respond with these sections: Fault Explanation, Troubleshooting Procedure,
Repair Recommendation, Evidence / Sources, and Safety Information. Cite the
chunk_id, section, and page supplied in the evidence. Clearly retain and label
all {SYNTHETIC_LABEL} knowledge as simulated/demo data, not official
documentation. Preserve all high-voltage safety information. State that all
recommendations must be verified by qualified service personnel.
"""


class OllamaClient(Protocol):
    def chat(self, **kwargs: Any) -> Any: ...


def _configured_model(model: str | None) -> str:
    configured_model = model if model is not None else os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)
    if not configured_model or not configured_model.strip():
        raise ValueError("OLLAMA_MODEL must be set to a non-empty model name.")
    return configured_model.strip()


def _default_client(host: str | None) -> OllamaClient:
    from ollama import Client

    return Client(host=host) if host else Client()


def _response_content(response: Any) -> str:
    message = response.get("message") if isinstance(response, Mapping) else getattr(response, "message", None)
    content = message.get("content") if isinstance(message, Mapping) else getattr(message, "content", None)
    if not isinstance(content, str):
        raise ValueError("Ollama returned a response without message content.")
    return content


def generate_technician_response(
    diagnostic_context: str,
    *,
    client: OllamaClient | None = None,
    model: str | None = None,
    host: str | None = None,
) -> str:
    """Generate a grounded response while passing Task 2.3 context unchanged."""
    if not diagnostic_context:
        raise ValueError("diagnostic_context must not be empty.")

    configured_model = _configured_model(model)
    configured_host = host if host is not None else os.getenv("OLLAMA_HOST")
    ollama_client = client or _default_client(configured_host)
    response = ollama_client.chat(
        model=configured_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": diagnostic_context},
        ],
        stream=False,
    )
    return _response_content(response)

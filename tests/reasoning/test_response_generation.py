import os
from unittest.mock import Mock, patch

from app.reasoning.response_generation import (
    DEFAULT_MODEL,
    SYNTHETIC_LABEL,
    SYSTEM_PROMPT,
    generate_technician_response,
)


def client_with_response(content="Grounded technician response."):
    client = Mock()
    client.chat.return_value = {"message": {"content": content}}
    return client


def test_passes_task_23_context_unchanged_to_ollama():
    context = "Technician Query\nCheck P0A80\n\nSafety / Evidence Notes"
    client = client_with_response()

    generate_technician_response(context, client=client)

    assert client.chat.call_args.kwargs["messages"][1] == {"role": "user", "content": context}


def test_system_prompt_requires_grounding_safety_and_synthetic_labels():
    assert "Use only the supplied diagnostic context as evidence." in SYSTEM_PROMPT
    assert SYNTHETIC_LABEL in SYSTEM_PROMPT
    assert "high-voltage safety information" in SYSTEM_PROMPT
    assert "qualified service personnel" in SYSTEM_PROMPT


def test_uses_configured_model():
    client = client_with_response()

    with patch.dict(os.environ, {"OLLAMA_MODEL": "custom-llama"}):
        generate_technician_response("Evidence", client=client)

    assert client.chat.call_args.kwargs["model"] == "custom-llama"


def test_uses_llama_31_8b_by_default_and_returns_response_string():
    client = client_with_response("Use the documented procedure.")

    with patch.dict(os.environ, {}, clear=True):
        response = generate_technician_response("Evidence", client=client)

    assert client.chat.call_args.kwargs["model"] == DEFAULT_MODEL
    assert response == "Use the documented procedure."
    assert isinstance(response, str)


def test_empty_model_configuration_fails_clearly_without_calling_ollama():
    client = client_with_response()

    with patch.dict(os.environ, {"OLLAMA_MODEL": ""}):
        try:
            generate_technician_response("Evidence", client=client)
        except ValueError as error:
            assert str(error) == "OLLAMA_MODEL must be set to a non-empty model name."
        else:
            raise AssertionError("Expected an empty OLLAMA_MODEL to raise ValueError")

    client.chat.assert_not_called()

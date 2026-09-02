from unittest.mock import MagicMock

from arxiv_pipeline.retrieval.models import RetrievedPaper
from arxiv_pipeline.synthesis.bedrock_backend import (
    BedrockGenerationBackend,
)


def make_paper(
    paper_id: str,
    passage: str,
) -> RetrievedPaper:
    return RetrievedPaper(
        paper_id=paper_id,
        passage=passage,
        arxiv_url=f"https://arxiv.org/abs/{paper_id}",
    )


def test_generate_builds_grounded_prompt_and_returns_model_text():
    client = MagicMock()

    client.converse.return_value = {
        "output": {
            "message": {
                "content": [
                    {
                        "text": (
                            "Sparse attention improves efficiency "
                            "[2606.11111]."
                        )
                    }
                ]
            }
        }
    }

    backend = BedrockGenerationBackend(
        client=client,
        model_id="test-model",
    )

    papers = [
        make_paper(
            "2606.11111",
            "Sparse attention reduces computation.",
        ),
        make_paper(
            "2606.22222",
            "Another method reduces memory use.",
        ),
    ]

    answer = backend.generate(
        question="How can attention be more efficient?",
        papers=papers,
    )

    assert answer == (
        "Sparse attention improves efficiency [2606.11111]."
    )

    client.converse.assert_called_once()

    _, kwargs = client.converse.call_args

    assert kwargs["modelId"] == "test-model"

    prompt = kwargs["messages"][0]["content"][0]["text"]

    assert "How can attention be more efficient?" in prompt
    assert "[2606.11111]" in prompt
    assert "Sparse attention reduces computation." in prompt
    assert "[2606.22222]" in prompt
    assert "Another method reduces memory use." in prompt


def test_generate_rejects_model_response_without_text():
    client = MagicMock()

    client.converse.return_value = {
        "output": {
            "message": {
                "content": [],
            }
        }
    }

    backend = BedrockGenerationBackend(
        client=client,
        model_id="test-model",
    )

    try:
        backend.generate(
            question="Explain attention",
            papers=[
                make_paper(
                    "2606.11111",
                    "Relevant evidence.",
                )
            ],
        )
    except RuntimeError as exc:
        assert str(exc) == (
            "generation backend returned no text"
        )
    else:
        raise AssertionError("Expected RuntimeError")

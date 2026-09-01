from unittest.mock import MagicMock, patch

import pytest
from botocore.exceptions import ClientError
from fastapi.testclient import TestClient

from arxiv_pipeline.api.main import app, get_bedrock_service
from arxiv_pipeline.api.models import (
    ResearchCitation,
    ResearchRequest,
)
from arxiv_pipeline.retrieval.models import RetrievedPaper


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_cached_service():
    get_bedrock_service.cache_clear()
    yield
    get_bedrock_service.cache_clear()


def test_ask_returns_answer_and_citations():
    service = MagicMock()

    service.ask.return_value = (
        "Transformers use self-attention [Source 1].",
        [
            ResearchCitation(
                paper_id="2606.12345",
                archive_id="arXiv_pdf_2606_001",
                year=2026,
                month=6,
                source_uri="s3://bucket/2606.12345.md",
                passage="Relevant transformer passage.",
                score=0.91,
            )
        ],
    )

    with patch(
        "arxiv_pipeline.api.main.get_bedrock_service",
        return_value=service,
    ):
        response = client.post(
            "/ask",
            json={
                "question": "How does transformer attention work?",
                "number_of_results": 5,
            },
        )

    assert response.status_code == 200

    body = response.json()

    assert body["answer"] == (
        "Transformers use self-attention [Source 1]."
    )
    assert len(body["citations"]) == 1
    citation = body["citations"][0]

    assert citation["paper_id"] == "2606.12345"
    assert citation["archive_id"] == "arXiv_pdf_2606_001"
    assert citation["year"] == 2026
    assert citation["month"] == 6
    assert citation["source_uri"] == "s3://bucket/2606.12345.md"
    assert citation["passage"] == "Relevant transformer passage."
    assert citation["score"] == 0.91
    assert "metadata" not in citation

    service.ask.assert_called_once_with(
        question="How does transformer attention work?",
        number_of_results=5,
    )


def test_ask_rejects_too_short_question():
    response = client.post(
        "/ask",
        json={
            "question": "a",
            "number_of_results": 5,
        },
    )

    assert response.status_code == 422


def test_ask_returns_502_for_bedrock_client_error():
    service = MagicMock()

    service.ask.side_effect = ClientError(
        error_response={
            "Error": {
                "Code": "ThrottlingException",
                "Message": "Rate exceeded",
            }
        },
        operation_name="Retrieve",
    )

    with patch(
        "arxiv_pipeline.api.main.get_bedrock_service",
        return_value=service,
    ):
        response = client.post(
            "/ask",
            json={
                "question": "Explain transformer attention",
                "number_of_results": 5,
            },
        )

    assert response.status_code == 502
    assert "AWS Bedrock request failed" in response.json()["detail"]


def test_ask_returns_500_for_missing_model_configuration():
    service = MagicMock()

    service.ask.side_effect = ValueError(
        "BEDROCK_MODEL_ID is required for answer generation."
    )

    with patch(
        "arxiv_pipeline.api.main.get_bedrock_service",
        return_value=service,
    ):
        response = client.post(
            "/ask",
            json={
                "question": "Explain transformer attention",
                "number_of_results": 5,
            },
        )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "BEDROCK_MODEL_ID is required for answer generation."
    )


def test_research_request_trims_question_and_defaults_max_papers():
    request = ResearchRequest(
        question="   How does transformer attention work?   "
    )

    assert request.question == "How does transformer attention work?"
    assert request.max_papers == 5


def test_research_request_rejects_unknown_fields():
    with pytest.raises(ValueError):
        ResearchRequest(
            question="How does transformer attention work?",
            max_papers=5,
            unexpected="not-allowed",
        )


@pytest.mark.parametrize(
    "invalid_max_papers",
    [
        0,
        11,
        5.0,
        "5",
        True,
        None,
    ],
)
def test_research_request_rejects_invalid_max_papers(invalid_max_papers):
    with pytest.raises(ValueError):
        ResearchRequest(
            question="How does transformer attention work?",
            max_papers=invalid_max_papers,
        )


def test_research_endpoint_uses_shared_retrieval_service():
    retrieval_service = MagicMock()

    retrieval_service.search.return_value = [
        RetrievedPaper(
            paper_id="2606.12345",
            archive_id="arXiv_pdf_2606_001",
            year=2026,
            month=6,
            passage="Relevant transformer passage.",
            arxiv_url="https://arxiv.org/abs/2606.12345",
            source_uri="s3://bucket/2606.12345.md",
            score=0.91,
        )
    ]

    with patch(
        "arxiv_pipeline.api.main.get_retrieval_service",
        return_value=retrieval_service,
    ):
        response = client.post(
            "/api/v1/research",
            json={
                "question": "How does transformer attention work?",
                "max_papers": 5,
            },
        )

    assert response.status_code == 200

    body = response.json()

    assert body["request_id"]
    assert response.headers["X-Request-ID"] == body["request_id"]
    assert response.headers["Cache-Control"] == "no-store"

    assert body["question"] == "How does transformer attention work?"
    assert body["citations"] == [
        {
            "paper_id": "2606.12345",
            "arxiv_url": "https://arxiv.org/abs/2606.12345",
            "passage": "Relevant transformer passage.",
        }
    ]

    assert "source_uri" not in body["citations"][0]
    assert "score" not in body["citations"][0]

    retrieval_service.search.assert_called_once_with(
        query="How does transformer attention work?",
        max_papers=5,
    )

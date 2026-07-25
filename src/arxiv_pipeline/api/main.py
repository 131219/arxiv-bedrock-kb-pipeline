from functools import lru_cache

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI, HTTPException

from arxiv_pipeline.api.bedrock_service import (
    BedrockKnowledgeBaseService,
)
from arxiv_pipeline.api.models import AskRequest, AskResponse


app = FastAPI(
    title="arXiv Research Paper Assistant",
    description=(
        "Retrieve and answer questions from arXiv papers indexed "
        "in Amazon Bedrock Knowledge Bases."
    ),
    version="0.1.0",
)


@lru_cache
def get_bedrock_service() -> BedrockKnowledgeBaseService:
    return BedrockKnowledgeBaseService()


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "healthy",
        "service": "arxiv-research-paper-assistant",
    }


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    try:
        service = get_bedrock_service()

        answer, citations = service.ask(
            question=request.question,
            number_of_results=request.number_of_results,
        )

        return AskResponse(
            answer=answer,
            citations=citations,
        )

    except (ClientError, BotoCoreError) as error:
        raise HTTPException(
            status_code=502,
            detail=f"AWS Bedrock request failed: {error}",
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected API error: {error}",
        ) from error

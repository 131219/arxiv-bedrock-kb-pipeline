from functools import lru_cache
from uuid import uuid4

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.responses import JSONResponse

from arxiv_pipeline.api.auth import (
    AuthenticationError,
    verify_cognito_access_token,
)
from arxiv_pipeline.api.bedrock_service import (
    BedrockKnowledgeBaseService,
)
from arxiv_pipeline.api.models import (
    AskRequest,
    AskResponse,
    ErrorDetail,
    ErrorResponse,
    ResearchRequest,
    ResearchResponse,
    WebsiteCitation,
)
from arxiv_pipeline.retrieval.service import (
    MalformedRetrievalResultError,
    PaperRetrievalService,
    RetrievalUnavailableError,
)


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


@lru_cache
def get_retrieval_service() -> PaperRetrievalService:
    return PaperRetrievalService(
        backend=get_bedrock_service(),
    )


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



@app.post("/api/v1/research", response_model=ResearchResponse)
def research(
    request: ResearchRequest,
    response: Response,
    authorization: str | None = Header(default=None),
) -> ResearchResponse:
    request_id = str(uuid4())

    response.headers["X-Request-ID"] = request_id
    response.headers["Cache-Control"] = "no-store"

    token = None

    if authorization and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()

    if not token:
        error_response = ErrorResponse(
            request_id=request_id,
            error=ErrorDetail(
                code="AUTHENTICATION_REQUIRED",
                message="Authentication is required.",
            ),
        )

        return JSONResponse(
            status_code=401,
            content=error_response.model_dump(),
            headers={
                "X-Request-ID": request_id,
                "Cache-Control": "no-store",
            },
        )

    try:
        verify_cognito_access_token(token)
    except AuthenticationError:
        error_response = ErrorResponse(
            request_id=request_id,
            error=ErrorDetail(
                code="AUTHENTICATION_REQUIRED",
                message="Authentication is required.",
            ),
        )

        return JSONResponse(
            status_code=401,
            content=error_response.model_dump(),
            headers={
                "X-Request-ID": request_id,
                "Cache-Control": "no-store",
            },
        )

    retrieval_service = get_retrieval_service()

    try:
        papers = retrieval_service.search(
            query=request.question,
            max_papers=request.max_papers,
        )
    except (
        RetrievalUnavailableError,
        MalformedRetrievalResultError,
    ):
        error_response = ErrorResponse(
            request_id=request_id,
            error=ErrorDetail(
                code="RESEARCH_UNAVAILABLE",
                message="Research service is temporarily unavailable.",
            ),
        )

        return JSONResponse(
            status_code=503,
            content=error_response.model_dump(),
            headers={
                "X-Request-ID": request_id,
                "Cache-Control": "no-store",
            },
        )

    except Exception:
        error_response = ErrorResponse(
            request_id=request_id,
            error=ErrorDetail(
                code="INTERNAL_ERROR",
                message="An internal error occurred.",
            ),
        )

        return JSONResponse(
            status_code=500,
            content=error_response.model_dump(),
            headers={
                "X-Request-ID": request_id,
                "Cache-Control": "no-store",
            },
        )

    if not papers:
        return ResearchResponse(
            request_id=request_id,
            question=request.question,
            answer=(
                "I could not find enough relevant research evidence "
                "to answer this question."
            ),
            citations=[],
        )

    citations = [
        WebsiteCitation(
            paper_id=paper.paper_id,
            arxiv_url=paper.arxiv_url,
            passage=paper.passage,
        )
        for paper in papers
    ]

    return ResearchResponse(
        request_id=request_id,
        question=request.question,
        answer="Synthesis is not implemented yet.",
        citations=citations,
    )

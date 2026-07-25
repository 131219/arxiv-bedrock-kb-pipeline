from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000,
        description="Question to answer from the arXiv Knowledge Base.",
    )
    number_of_results: int = Field(
        default=5,
        ge=1,
        le=20,
    )


class Citation(BaseModel):
    source_uri: str | None = None
    text: str
    score: float | None = None
    metadata: dict[str, object] = Field(default_factory=dict)


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]

from typing import Any, Protocol

from arxiv_pipeline.retrieval.models import RetrievedPaper


class RetrievalBackend(Protocol):
    def retrieve(
        self,
        question: str,
        number_of_results: int,
    ) -> list[dict[str, Any]]: ...


class PaperRetrievalService:
    def __init__(
        self,
        backend: RetrievalBackend,
    ) -> None:
        self._backend = backend

    def search(
        self,
        query: str,
        max_papers: int,
    ) -> list[RetrievedPaper]:
        candidate_count = min(max_papers * 3, 20)

        raw_results = self._backend.retrieve(
            question=query,
            number_of_results=candidate_count,
        )

        papers: list[RetrievedPaper] = []
        seen_paper_ids: set[str] = set()

        for result in raw_results:
            metadata = result.get("metadata") or {}
            content = result.get("content") or {}

            paper_id = metadata.get("paper_id")
            if not paper_id:
                raise ValueError("retrieval result is missing paper_id")

            if paper_id in seen_paper_ids:
                continue

            paper = RetrievedPaper(
                paper_id=paper_id,
                archive_id=metadata.get("archive_id"),
                year=metadata.get("target_year"),
                month=metadata.get("target_month"),
                passage=content.get("text", ""),
                arxiv_url=f"https://arxiv.org/abs/{paper_id}",
                source_uri=result.get("location", {}).get("s3Location", {}).get("uri"),
                score=result.get("score"),
            )

            papers.append(paper)
            seen_paper_ids.add(paper_id)

            if len(papers) == max_papers:
                break

        return papers

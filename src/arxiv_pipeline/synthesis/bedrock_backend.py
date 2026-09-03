from typing import Any

from botocore.exceptions import ClientError

from arxiv_pipeline.retrieval.models import RetrievedPaper
from arxiv_pipeline.synthesis.service import SynthesisUnavailableError


class BedrockGenerationBackend:
    def __init__(
        self,
        client: Any,
        model_id: str,
    ) -> None:
        self._client = client
        self._model_id = model_id

    def _build_prompt(
        self,
        question: str,
        papers: list[RetrievedPaper],
    ) -> str:
        source_sections: list[str] = []

        for paper in papers:
            source_sections.append(
                f"[{paper.paper_id}]\n"
                f"{paper.passage}"
            )

        sources = "\n\n".join(source_sections)

        return (
            "Answer the user's research question using only the "
            "provided arXiv evidence.\n\n"
            "Rules:\n"
            "1. Do not use facts that are not supported by the evidence.\n"
            "2. Cite research claims using exact [paper_id] citations.\n"
            "3. Only cite paper IDs provided below.\n"
            "4. If the evidence is insufficient, say so clearly.\n\n"
            f"Question:\n{question}\n\n"
            f"Evidence:\n{sources}"
        )

    def generate(
        self,
        question: str,
        papers: list[RetrievedPaper],
    ) -> str:
        prompt = self._build_prompt(
            question=question,
            papers=papers,
        )

        try:
            response = self._client.converse(
                modelId=self._model_id,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "text": prompt,
                            }
                        ],
                    }
                ],
                inferenceConfig={
                    "maxTokens": 1000,
                    "temperature": 0.1,
                    "topP": 0.9,
                },
            )
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code")

            if error_code in {
                "ThrottlingException",
                "ServiceUnavailableException",
            }:
                raise SynthesisUnavailableError(
                    "generation is temporarily unavailable"
                ) from exc

            raise

        content_blocks = (
            response
            .get("output", {})
            .get("message", {})
            .get("content", [])
        )

        answer_parts = [
            block["text"]
            for block in content_blocks
            if isinstance(block, dict)
            and isinstance(block.get("text"), str)
        ]

        if not answer_parts:
            raise SynthesisUnavailableError(
                "generation returned no usable text"
            )

        return "\n".join(answer_parts)

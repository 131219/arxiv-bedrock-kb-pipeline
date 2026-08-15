import os
from typing import Any

import boto3

from arxiv_pipeline.api.models import Citation


class BedrockKnowledgeBaseService:
    def __init__(self) -> None:
        self.region = os.getenv("AWS_REGION", "us-east-1")

        self.knowledge_base_id = os.getenv(
            "BEDROCK_KNOWLEDGE_BASE_ID",
            "L5V7IRHDAG",
        )

        # Optional now.
        # MCP retrieval does not require a generative model.
        self.model_id = os.getenv("BEDROCK_MODEL_ID")

        # Used for Knowledge Base retrieval.
        self.agent_runtime = boto3.client(
            "bedrock-agent-runtime",
            region_name=self.region,
        )

        # Only create the generative Bedrock client if a model is configured.
        self.bedrock_runtime = (
            boto3.client(
                "bedrock-runtime",
                region_name=self.region,
            )
            if self.model_id
            else None
        )

    def retrieve(
        self,
        question: str,
        number_of_results: int,
    ) -> list[dict[str, Any]]:
        """
        Retrieve semantically relevant chunks from the Bedrock Knowledge Base.
        """
        response = self.agent_runtime.retrieve(
            knowledgeBaseId=self.knowledge_base_id,
            retrievalQuery={
                "text": question,
            },
            retrievalConfiguration={
                "managedSearchConfiguration": {
                    "numberOfResults": number_of_results,
                }
            },
        )

        return response.get("retrievalResults", [])

    @staticmethod
    def _extract_text(result: dict[str, Any]) -> str:
        """
        Extract text content from one Bedrock retrieval result.
        """
        content = result.get("content", {})

        if "text" in content:
            return content["text"]

        return ""

    @staticmethod
    def _extract_source_uri(
        result: dict[str, Any],
    ) -> str | None:
        """
        Extract the original source URI from a Bedrock retrieval result.
        """
        location = result.get("location", {})

        s3_location = location.get("s3Location")
        if s3_location:
            return s3_location.get("uri")

        web_location = location.get("webLocation")
        if web_location:
            return web_location.get("url")

        return None

    def _build_context(
        self,
        retrieval_results: list[dict[str, Any]],
    ) -> str:
        """
        Convert retrieval results into context for an LLM prompt.
        """
        context_sections: list[str] = []

        for index, result in enumerate(
            retrieval_results,
            start=1,
        ):
            text = self._extract_text(result)[:500]
            source_uri = self._extract_source_uri(result)

            context_sections.append(
                f"[Source {index}]\n" f"URI: {source_uri or 'unknown'}\n" f"{text}"
            )

        return "\n\n".join(context_sections)

    def generate_answer(
        self,
        question: str,
        retrieval_results: list[dict[str, Any]],
    ) -> str:
        """
        Generate a final answer using a configured Bedrock foundation model.

        This is optional and is not required by the MCP retrieval path.
        """
        if not self.model_id or self.bedrock_runtime is None:
            raise ValueError("BEDROCK_MODEL_ID is required for answer generation.")

        context = self._build_context(retrieval_results)

        prompt = (
            "Answer the user's question using only the provided "
            "arXiv source passages.\n\n"
            "Rules:\n"
            "1. Do not invent facts not found in the sources.\n"
            "2. When possible, cite sources as [Source 1], "
            "[Source 2], and so on.\n"
            "3. If the sources do not contain enough information, "
            "say that clearly.\n\n"
            f"Question:\n{question}\n\n"
            f"Sources:\n{context}"
        )

        response = self.bedrock_runtime.converse(
            modelId=self.model_id,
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

        content_blocks = (
            response.get("output", {}).get("message", {}).get("content", [])
        )

        answer_parts = [block["text"] for block in content_blocks if "text" in block]

        if not answer_parts:
            raise RuntimeError("Bedrock returned no text response.")

        return "\n".join(answer_parts)

    def ask(
        self,
        question: str,
        number_of_results: int,
    ) -> tuple[str, list[Citation]]:
        """
        Retrieve relevant chunks and optionally generate an answer.

        This method is used by the existing FastAPI /ask endpoint.
        """
        retrieval_results = self.retrieve(
            question=question,
            number_of_results=number_of_results,
        )

        if not retrieval_results:
            return (
                "I could not find relevant information in the " "arXiv Knowledge Base.",
                [],
            )

        answer = self.generate_answer(
            question=question,
            retrieval_results=retrieval_results,
        )

        citations = [
            Citation(
                source_uri=self._extract_source_uri(result),
                text=self._extract_text(result),
                score=result.get("score"),
                metadata=result.get("metadata", {}),
            )
            for result in retrieval_results
        ]

        return answer, citations

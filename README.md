# arXiv Bedrock Knowledge Base Pipeline

Private proof-of-concept project for converting arXiv PDF archives into
normalized Markdown documents and indexing them with Amazon Bedrock Knowledge Bases.

## Initial POC scope

1. Process one small TAR archive or controlled sample TAR locally.
2. Extract one PDF at a time.
3. Convert each PDF to Markdown.
4. Create a metadata sidecar for each paper.
5. Upload outputs to an S3 knowledge-base prefix.
6. Add AWS Batch/Fargate and Step Functions after local processing is reliable.
7. Connect the S3 prefix to Amazon Bedrock Knowledge Bases.

## Project structure

```text
src/arxiv_pipeline/
  common/       Shared models and helpers
  manifest/     Manifest and work-list logic
  processor/    TAR/PDF processing
  validation/   Output validation
infrastructure/
  step-functions/
tests/
  unit/
  integration/
docs/
scripts/
```

## Local setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Security

Never commit AWS access keys, secret keys, session tokens, `.env` files,
downloaded papers, TAR archives, or Terraform state.

# AWS-Native arXiv Research Paper Assistant

An end-to-end distributed pipeline that processes arXiv PDF archives, converts research papers to Markdown, indexes them in Amazon Bedrock Knowledge Bases, and exposes grounded question answering through FastAPI.

## Architecture

```text
arXiv Requester-Pays S3
        |
        v
Manifest JSONL in Amazon S3
        |
        v
EventBridge Scheduler
        |
        v
AWS Step Functions Distributed Map
        |
        v
AWS Batch on Fargate
        |
        +--> Download one TAR archive
        +--> Extract every PDF
        +--> Convert PDFs to Markdown
        +--> Create metadata sidecars
        +--> Validate uploaded outputs
        +--> Write success/failure markers
        |
        v
Amazon S3 processed documents
        |
        v
Amazon Bedrock Knowledge Base ingestion
        |
        v
FastAPI /ask endpoint
        |
        v
Grounded answer with citations
Features
Processes every PDF inside each arXiv TAR archive
Uses AWS Batch on Fargate for scalable processing
Uses Step Functions Distributed Map for archive-level fan-out
Reads JSONL work lists directly from Amazon S3
Supports configurable parallelism
Generates Markdown and Bedrock-compatible metadata sidecars
Records failed papers in JSONL reports
Creates archive-level _SUCCESS.json and _FAILURE.json markers
Skips completed archives during reruns
Validates Markdown and metadata object counts
Enforces a configurable failure-rate threshold
Automatically starts and monitors Bedrock ingestion
Provides FastAPI /health and /ask endpoints
Returns grounded answers with retrieved citations and metadata
Sends failure alerts through EventBridge, CloudWatch, SNS, and email
Processing flow
TAR archive
    |
    v
Extract all PDFs
    |
    v
Extract PDF text
    |
    v
Generate Markdown
    |
    +--> paper.md
    +--> paper.md.metadata.json
    |
    v
Validate S3 outputs
    |
    +--> _SUCCESS.json
    +--> _FAILURE.json
    +--> failed-items.jsonl
S3 layout
processed/
  arXiv_pdf_2606_001/
    2606.00001.md
    2606.00001.md.metadata.json

status/
  arxiv/
    arXiv_pdf_2606_001/
      _SUCCESS.json

reports/
  arxiv-2026-06/
    arXiv_pdf_2606_001/
      failed-items.jsonl

orchestration/
  manifests/
    arxiv-2026-06.jsonl

runs/
  arxiv-2026-06/
    summary.json
Idempotency and validation

Before processing an archive, the worker checks:

status/arxiv/<archive-id>/_SUCCESS.json

If the marker exists, the archive is skipped.

After processing, the worker verifies:

Markdown object count == successful paper count
Metadata object count == successful paper count
Failure rate <= configured threshold

The success marker is written only after validation passes.

Step Functions workflow

The workflow uses a true Distributed Map:

{
  "ProcessorConfig": {
    "Mode": "DISTRIBUTED",
    "ExecutionType": "STANDARD"
  }
}

The workflow:

Reads the JSONL manifest from S3
Starts one child execution per TAR archive
Submits Batch jobs using batch:submitJob.sync
Waits for archive processing to complete
Starts Bedrock Knowledge Base ingestion
Polls ingestion status
Finishes only after ingestion succeeds
Project structure
src/arxiv_pipeline/
  api/
    main.py
    models.py
    bedrock_service.py
  common/
  manifest/
  processor/
    main.py
    worker.py
    downloader.py
    extractor.py
    pdf_parser.py
    markdown_writer.py
    uploader.py

infrastructure/
  batch/
  eventbridge/
  iam/
  step-functions/

docs/
tests/
scripts/
Local setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
Run the FastAPI service
export AWS_PROFILE=arxiv-pipeline
export AWS_REGION=us-east-1
export BEDROCK_KNOWLEDGE_BASE_ID=L5V7IRHDAG
export BEDROCK_MODEL_ID=us.amazon.nova-2-lite-v1:0

uvicorn arxiv_pipeline.api.main:app \
  --app-dir src \
  --host 127.0.0.1 \
  --port 8000 \
  --reload

Health check:

curl http://127.0.0.1:8000/health

Ask a question:

curl -X POST \
  http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is Shu Dao?",
    "number_of_results": 5
  }'

Interactive API documentation:

http://127.0.0.1:8000/docs
Monitoring

The project includes:

AWS Batch logs in CloudWatch
30-day log retention
EventBridge rule for failed Batch jobs
EventBridge rule for failed, timed-out, or aborted workflows
CloudWatch alarm for Step Functions failures
SNS email notifications
Security

Implemented:

S3 Block Public Access
SSE-S3 encryption
S3 versioning
Separate IAM roles for Batch, Step Functions, and EventBridge Scheduler
Prefix-scoped S3 permissions
AWS SSO and MFA
No credentials stored in source code
Immutable Docker image tags for Batch revisions

Current POC networking:

Public VPC subnets
Internet Gateway
Fargate public IP enabled

Recommended production hardening:

Private subnets
NAT gateway
VPC endpoints
Customer-managed KMS keys
Restricted security-group egress
Infrastructure as code
Validation results

The system was validated with:

One complete TAR archive
132 PDFs processed
132 Markdown files generated
132 metadata sidecars generated
Zero paper failures
Three Distributed Map child executions
Three child executions succeeded
Zero child execution failures
Automatic Bedrock ingestion completed
FastAPI returned grounded answers with citations

The June 2026 manifest contains:

239 TAR archives
Approximately 31,999 papers

Current indexed corpus:

35+ TAR archives processed
5,000+ papers indexed in the Bedrock Knowledge Base

After the single-archive validation above, the pipeline was scaled to 35+ archives. The complete monthly workload has not been launched yet, to avoid unplanned AWS costs.

Project status

The project is complete as an end-to-end, portfolio-ready cloud application and production-oriented pilot.

Optional future improvements:

Process the complete June 2026 dataset
Deploy FastAPI to ECS Fargate or App Runner
Add Terraform or AWS CDK
Move processing to private subnets
Add customer-managed KMS encryption
Expand unit, integration, load, and failure testing
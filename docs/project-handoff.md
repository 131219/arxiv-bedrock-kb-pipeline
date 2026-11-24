# arXiv → Bedrock → MCP Project Handoff

Last updated: 2026-11-24

## Project Goal

Build a production-quality AWS-native AI research paper assistant:

arXiv
→ ingestion pipeline
→ S3 corpus
→ Amazon Bedrock Knowledge Base
→ retrieval service
→ MCP server
→ AI client such as ChatGPT or Claude.

The current corpus is intentionally frozen.

Do NOT start the full June 2026 backfill unless explicitly requested.

---

# 1. AWS Environment

Region:
us-east-1

AWS CLI profile:
arxiv-pipeline

AWS account:
559050237716

Corpus bucket:
arxiv-bedrock-kb-prateek-559050237716

Bedrock Knowledge Base:
L5V7IRHDAG

Bedrock Data Source:
YX4U92DHGS

Step Functions state machine:
arn:aws:states:us-east-1:559050237716:stateMachine:arxiv-ingestion-pipeline-dev

Batch queue:
arxiv-job-queue-dev

Batch compute environment:
arxiv-fargate-compute-dev

Batch job definition:
arxiv-pipeline-job-dev

DynamoDB processing ledger:
arxiv-archive-processing-dev

---

# 2. Current Ingestion Architecture

arXiv requester-pays S3
→ Manifest Parser Lambda
→ JSONL worklist
→ Step Functions Distributed Map
→ AWS Batch Fargate
→ TAR download
→ PDF extraction
→ text parsing
→ Markdown sanitization
→ Markdown + metadata upload to S3
→ per-archive success/failure markers
→ DynamoDB processing ledger
→ centralized output validation
→ Bedrock Knowledge Base ingestion
→ Bedrock ingestion status/document failure validation
→ run summary

---

# 3. Ingestion Status

The ingestion pipeline is effectively production-hardened.

Completed:

- requester-pays arXiv S3 downloading
- official monthly manifest parsing
- JSONL worklists
- Step Functions Distributed Map
- AWS Batch Fargate workers
- PDF extraction/parsing
- Markdown sanitization
- Markdown + metadata S3 output
- success/failure markers
- DynamoDB archive processing ledger
- persistent skip/resume behavior
- centralized validation
- Bedrock Knowledge Base ingestion
- Bedrock document-failure validation
- dedicated Batch security group
- monitoring cleanup
- old non-dev Batch resource cleanup
- GitHub Actions CI
- Ruff
- pytest
- Python compile validation
- CloudFormation linting
- Docker image validation
- GitHub OIDC authentication to AWS
- immutable Git-SHA ECR image tags
- CloudFormation deployment from CI
- processing stack deployment from CI
- workflow stack deployment from CI
- deployed Batch image SHA verification

Current tests:
28 passing.

---

# 4. skip_completed Semantics

The intended behavior is now implemented.

skip_completed=true:
completed archives are skipped.

skip_completed=false:
existing success markers do not prevent processing and the archive is
intentionally reprocessed.

Propagation path:

Step Functions execution input
→ Map ItemSelector
→ Batch parameters
→ Batch JobDefinition
→ --skip-completed CLI argument
→ argparse boolean
→ process_archive()
→ worker marker decision

Regression tests were added.

---

# 5. Legacy Marker Acceptance Test

Legacy archive tested:

arXiv_pdf_2606_001

The old marker lacked:

- markdown_object_count
- metadata_object_count
- output_validation_passed

A controlled execution was run with:

year=2026
month=6
archive_limit=1
skip_completed=false
max_concurrency=1

The execution SUCCEEDED.

Final marker:

expected_item_count: 132
discovered_pdf_count: 132
successful_count: 132
failed_count: 0
markdown_object_count: 132
metadata_object_count: 132
output_validation_passed: true

This proves forced reprocessing and legacy-marker refresh work.

---

# 6. Docker / Batch Architecture Fix

GitHub-hosted runners were producing linux/amd64 images.

The Batch JobDefinition previously requested ARM64, causing:

exec /usr/local/bin/python: exec format error

Batch runtime was changed to:

CpuArchitecture: X86_64

A real CI deployment verified the corrected JobDefinition.

---

# 7. CI/CD Current State

A push to main now performs:

tests
→ lint
→ syntax validation
→ CloudFormation validation
→ Docker builds
→ GitHub OIDC authentication
→ immutable ECR push/reuse
→ deploy arxiv-processing-dev
→ deploy arxiv-workflow-dev
→ verify Batch image == github.sha

This flow has completed successfully.

Remaining GitHub Actions warning:

Node.js 20 deprecation warning from some actions.

This is cleanup, not currently a blocker.

---

# 8. Corpus Scope

Original June 2026 target was roughly:

239 TAR archives
~31,999 PDFs
~126.6 GB

The full June backfill is intentionally postponed.

Do not automatically process another archive on every CI deployment.

The existing corpus is being used to build the MCP product first.

---

# 9. MCP Current State

There is existing MCP/API work in a git stash.

Approximate stash name:

mcp-api-work-in-progress

Do NOT blindly pop it.

First inspect:

git stash list

and inspect the stash contents before restoring.

Known MCP work includes approximately:

requirements-api.txt

src/arxiv_pipeline/api/bedrock_service.py

src/arxiv_pipeline/mcp/

The MCP Python package is version 2.x.

A local MCP server was already successfully initialized.

A real MCP client successfully called:

search_papers

Bedrock retrieval already worked locally through the MCP path.

---

# 10. Remaining MCP/Product Work

After ingestion documentation:

1. Inspect MCP stash safely.
2. Restore MCP/API work.
3. Re-run tests.
4. Finish typed MCP response models.
5. Return clean paper metadata/citations.
6. Do not expose raw Bedrock metadata.
7. Add retrieval diversification where useful.
8. Add MCP error handling and timeouts.
9. Add MCP unit/integration tests.
10. Production-host the MCP service in AWS.
11. Add authentication/authorization.
12. Connect ChatGPT and/or Claude as a real client.
13. Add observability.
14. Add retrieval evaluations.
15. Add final architecture documentation.
16. Add production/demo runbook.

---

# 11. Immediate Next Step

Create:

docs/ingestion-runbook.md

The runbook should document:

- starting ingestion
- normal skip_completed=true runs
- forced skip_completed=false runs
- monitoring Step Functions
- inspecting Distributed Map failures
- inspecting Batch failures
- CloudWatch Batch logs
- checking success/failure markers
- centralized validation reports
- Bedrock ingestion checks
- retry/resume/recovery procedures

After the runbook is complete, treat the ingestion phase as DONE and
move to restoring the MCP work.

---

# Working Style

Build one small step at a time.

Prefer terminal commands.

Do not make many unrelated changes at once.

Inspect actual AWS/code/log output before diagnosing failures.

Explain AWS and code concepts in beginner-friendly language while building.

The user wants to understand the project well enough to explain its
architecture and engineering decisions in interviews.

---

# 12. MCP Milestone - 2026-08-14

The previously stashed MCP work has been safely restored and committed.

Git commit:

14aac25 - Add typed MCP paper search integration

Implemented:

- MCP dependency added to requirements-api.txt
- Bedrock retrieval works without requiring BEDROCK_MODEL_ID
- MCP server created at src/arxiv_pipeline/mcp/server.py
- search_papers MCP tool implemented
- PaperSearchResult Pydantic model
- SearchPapersResponse Pydantic model
- raw Bedrock metadata removed from the public MCP response
- query validation
- top_k validation
- MCP unit tests added

Current automated test suite:

34 tests passing.

A real local MCP integration test was completed successfully.

Live flow proven:

MCP Client
→ Streamable HTTP MCP server
→ search_papers
→ BedrockKnowledgeBaseService.retrieve()
→ Amazon Bedrock Knowledge Base
→ real arXiv paper passages
→ typed MCP response

Test query:

transformer attention

top_k:

3

Real results were returned with:

- paper_id
- archive_id
- year
- month
- text
- source_uri
- retrieval score

No raw Bedrock metadata was exposed.

GitHub Actions CI also passed after this MCP commit.

---

# 13. Current Immediate Next Step

Begin production MCP hosting using Amazon Bedrock AgentCore Runtime.

Target architecture:

ChatGPT / Claude / MCP client
→ authenticated MCP connection
→ Amazon Bedrock AgentCore Runtime
→ arxiv-research-mcp
→ search_papers
→ Amazon Bedrock Knowledge Base
→ arXiv corpus

Before deployment:

1. Verify AgentCore Runtime service requirements.
2. Adapt MCP server binding for AgentCore.
3. Add production container/deployment configuration.
4. Create AgentCore IAM execution role.
5. Give runtime least-privilege access to Bedrock KB retrieval.
6. Deploy Runtime.
7. Invoke deployed MCP server.
8. Add authentication.
9. Connect external MCP client.
10. Add observability and production acceptance tests.

---

# 14. AgentCore Container Compatibility Milestone - 2026-08-14

The MCP service has now been prepared and validated for Amazon Bedrock AgentCore Runtime.

Changes completed:

- Added dedicated Dockerfile.mcp
- MCP server now binds to 0.0.0.0
- MCP server listens on port 8000
- MCP endpoint remains /mcp
- MCP transport remains Streamable HTTP
- MCP runtime remains stateless with JSON responses

A dedicated ARM64 MCP container image was built successfully.

Verification:

- docker image architecture: arm64
- container started successfully
- Uvicorn listened on http://0.0.0.0:8000
- StreamableHTTP session manager started successfully

Automated validation:

- 34 tests passing
- Ruff clean
- GitHub Actions CI run 31856229537 completed successfully

Latest production checkpoint:

Local MCP retrieval and container compatibility are complete.

Current flow proven:

MCP Client
→ search_papers
→ Bedrock Knowledge Base
→ typed paper search results

AgentCore container contract proven locally:

Dockerfile.mcp
→ linux/arm64
→ 0.0.0.0:8000
→ /mcp

Immediate next step:

1. Create a dedicated ECR repository for the MCP image.
2. Push the ARM64 MCP image.
3. Create a least-privilege AgentCore Runtime execution IAM role.
4. Grant the runtime permission to retrieve from Bedrock Knowledge Base L5V7IRHDAG.
5. Create the AgentCore Runtime.
6. Invoke the hosted MCP endpoint.
7. Add production authentication.
8. Connect an external MCP client.
9. Add observability and final acceptance tests.

Do not start a full arXiv June backfill. The corpus remains intentionally frozen while the product layer is completed.

---

# 15. Hosted AgentCore MCP Milestone - 2026-08-15

The MCP server is now deployed and working on Amazon Bedrock AgentCore Runtime.

## AgentCore Runtime

Runtime name:

arxiv_mcp_dev

Runtime ID:

arxiv_mcp_dev-gZXNL0AOF2

Runtime ARN:

arn:aws:bedrock-agentcore:us-east-1:559050237716:runtime/arxiv_mcp_dev-gZXNL0AOF2

Runtime version:

1

Runtime status:

READY

## MCP ECR Repository

Repository:

arxiv-mcp-dev

Repository URI:

559050237716.dkr.ecr.us-east-1.amazonaws.com/arxiv-mcp-dev

Repository settings:

- immutable image tags
- scan on push enabled
- AES256 encryption

Current MCP image tag:

09924642cbc3ce4504266db50ea243fbb9fd06ce

Current image digest:

sha256:d6fc6cc794cf8dc14ffd5e3a33f530659280703e298a1f5d5f544c233debeff3

Architecture:

linux/arm64

A Docker provenance/attestation manifest issue was discovered during the first ECR push.

The first push registered only an in-toto/SLSA provenance artifact instead of the runnable container manifest.

The image was rebuilt and pushed successfully using:

docker buildx build
--platform linux/arm64
--provenance=false
--push

The final ECR image is an active runnable Docker manifest.

## AgentCore Execution Identity

Execution role:

arn:aws:iam::559050237716:role/arxiv-agentcore-runtime-dev

The trust policy is restricted to:

- bedrock-agentcore.amazonaws.com
- AWS account 559050237716
- AgentCore resources in us-east-1

The runtime permission policy is intended to provide least-privilege access for:

- pulling the MCP image from arxiv-mcp-dev
- Bedrock Knowledge Base retrieval
- runtime logging

The MCP service does not currently require bedrock:InvokeModel because search_papers performs Knowledge Base retrieval only.

## Hosted MCP Validation

The AgentCore Runtime successfully passed MCP initialization.

Hosted flow proven:

AWS CLI
→ AgentCore Runtime
→ arxiv-research-mcp
→ MCP initialize
→ HTTP 200

The hosted MCP server successfully advertised:

search_papers

through MCP tools/list.

The exposed tool schema includes:

Input:

- query
- top_k

Output:

- query
- result_count
- results
  - paper_id
  - archive_id
  - year
  - month
  - text
  - source_uri
  - score

## Full Hosted Retrieval Test

A real MCP tools/call request was executed against the AgentCore-hosted search_papers tool.

Test query:

transformer attention

top_k:

3

The hosted MCP server successfully returned three real arXiv Knowledge Base results.

This proves the complete hosted path:

AgentCore Runtime
→ MCP server
→ search_papers
→ BedrockKnowledgeBaseService
→ Amazon Bedrock Knowledge Base
→ real arXiv passages
→ typed MCP response

The core hosted MCP deployment is therefore working end-to-end.

## Current Development Branch

New development is no longer performed directly on main.

Current branch:

feature/agentcore-runtime

Target development workflow:

feature branch
→ tests
→ push
→ Pull Request
→ CI
→ merge to main
→ environment promotion

Do not merge the AgentCore feature into main yet.

## Immediate Next Step

Add secure external client access.

Target:

Claude / ChatGPT
→ authenticated remote MCP connection
→ AgentCore Runtime
→ search_papers
→ Bedrock Knowledge Base

Next work:

1. Determine the production authentication model for AgentCore MCP clients.
2. Configure client-compatible authentication.
3. Connect Claude to the hosted MCP server.
4. Test real search_papers tool use from Claude.
5. Connect ChatGPT to the hosted MCP server.
6. Test real search_papers tool use from ChatGPT.
7. Add AgentCore observability and error handling.
8. Add MCP CI/CD deployment automation.
9. Add dev/staging/prod promotion.
10. Add integration, E2E, smoke, load, security, and rollback testing.

The June arXiv corpus remains intentionally frozen while the product and production layers are completed.

---

# 16. ChatGPT MCP Integration Milestone - 2026-08-15

The AgentCore-hosted MCP server is now successfully connected to ChatGPT through OAuth.

## Cognito Authentication

Created Cognito resources for secure external MCP access:

User pool:

us-east-1_7iSH7E7pu

User pool name:

arxiv-mcp-dev-users

Cognito domain:

arxiv-mcp-dev-559050237716

Managed Login status:

ACTIVE

Created a development test user:

mcp-dev-user

Verified:

- Status: CONFIRMED
- Enabled: true

Created a terminal test OAuth client and confirmed Cognito can issue:

- access token
- ID token
- refresh token

AgentCore Runtime was updated with a custom JWT authorizer.

JWT validation was tested directly:

Unauthenticated request:

401 Unauthorized

Authenticated Cognito JWT request:

HTTP 200

This proves AgentCore rejects requests without authentication and accepts valid Cognito JWTs.

## ChatGPT OAuth Client

Created a dedicated Cognito OAuth client for ChatGPT:

Client name:

arxiv-mcp-chatgpt-dev

Client ID:

ce6d0h8gdtkandm23f5gdv176

OAuth flow:

Authorization Code

Registered ChatGPT callback:

https://chatgpt.com/connector/oauth/CFrLe6qZhILm

Scopes:

- openid
- email
- profile

No client secret is used.

A Cognito Managed Login branding resource was created for this client using Cognito-provided defaults.

A Cognito resource server was also created using the exact AgentCore invocation URI as the OAuth resource identifier.

## AgentCore OAuth Configuration

AgentCore Runtime version:

3

Runtime status:

READY

Allowed Cognito clients include:

- terminal development client
- ChatGPT OAuth client

ChatGPT successfully discovered the OAuth metadata exposed by AgentCore and authenticated through Cognito.

## ChatGPT MCP Tool Discovery

ChatGPT successfully connected to:

arXiv Research Assistant

and discovered the MCP action:

search_papers

The action schema exposed:

Input:

- query
- top_k

Output:

- query
- result_count
- paper results

## Full ChatGPT End-to-End Test

A real ChatGPT conversation invoked the MCP tool using:

query:

transformer attention

top_k:

3

Returned results:

1. paper_id 2606.04032
2. paper_id 2606.00111
3. paper_id 2606.00892

The returned retrieval scores matched the previously validated direct MCP / AgentCore results.

This proves the complete user-facing path:

User
→ ChatGPT
→ Cognito OAuth
→ AgentCore Runtime
→ MCP server
→ search_papers
→ Amazon Bedrock Knowledge Base
→ arXiv corpus
→ ChatGPT response

ChatGPT MCP integration is now functionally complete for the current V1 backend.

## Current MCP Status

Completed:

- local MCP server
- search_papers tool
- typed response models
- unit tests
- local real Bedrock retrieval
- ARM64 MCP container
- ECR image
- AgentCore Runtime
- IAM execution role
- least-privilege Bedrock retrieval permission
- Cognito authentication
- AgentCore JWT validation
- OAuth resource configuration
- ChatGPT OAuth integration
- ChatGPT tool discovery
- real ChatGPT search_papers invocation

Remaining MCP/product work:

1. research synthesis / cited-answer layer
2. improved result ranking and deduplication
3. robust production error handling and retry behavior
4. observability and SLOs
5. MCP deployment automation in CI/CD
6. dev/staging/prod promotion
7. integration / E2E / smoke / load / security testing
8. rollback strategy
9. production runbooks
10. customer-facing web product for V1

The June corpus remains intentionally frozen while the V1 product layer is built.

## Synthesis API citation refactor milestone

Completed on feature branch `feature/agentcore-runtime`.

Commit:
`75d47fc` — `refactor synthesis citations with stable paper ids`

Changes:
- Replaced raw API citation metadata with product-facing `ResearchCitation`.
- Citation fields now include:
  - `paper_id`
  - `archive_id`
  - `year`
  - `month`
  - `source_uri`
  - `passage`
  - `score`
- Removed direct exposure of Bedrock internal metadata from `/ask`.
- Normalized Bedrock numeric metadata such as `2026.0` and `6.0` to integer year/month values.
- Synthesis context now identifies sources using stable paper IDs:
  - `[Paper 2606.04032]`
- Prompt now instructs the LLM to cite research claims using stable paper IDs such as:
  - `[2606.04032]`
  instead of generic `[Source 1]`.
- Added API tests for:
  - successful `/ask`
  - request validation
  - Bedrock ClientError handling
  - missing model configuration
- Added Bedrock service tests for:
  - citation normalization
  - missing `paper_id`
  - paper-ID context generation

Validation:
- `pytest -q` → 41 passed
- Ruff checks passed
- Changes pushed to `origin/feature/agentcore-runtime`

Next step:
Run the synthesis path against a real Bedrock LLM and verify:

Question
→ Bedrock KB retrieval
→ paper-ID grounded context
→ Bedrock LLM answer
→ inline citations like `[2606.04032]`
→ structured `ResearchCitation` response

## MCP retrieval deduplication milestone

Completed on feature branch `feature/agentcore-runtime`.

Changes:
- Updated `search_papers(top_k=N)` so `top_k` now means unique papers, not raw Bedrock chunks.
- MCP now retrieves extra candidate chunks internally:
  - `candidate_count = min(top_k * 3, 20)`
- Results are deduplicated by `paper_id`.
- For duplicate chunks from the same paper, the first/highest-ranked Bedrock result is kept.
- Search stops once the requested number of unique papers is collected.
- No month/year filter is applied; the product intentionally searches all papers currently indexed in the Bedrock Knowledge Base.

Validation:
- Added unit coverage for duplicate-paper removal.
- `pytest -q tests/unit/test_mcp_server.py` → 7 passed.
- Full test suite → 42 passed.
- Ruff checks passed.
- Real Bedrock validation with query `transformer attention` returned 5 unique paper IDs:
  - `2606.04032`
  - `2606.00111`
  - `2606.00892`
  - `2606.01601`
  - `2606.00077`

Corpus clarification:
- The KB currently contains papers beyond June 2026, including July test/ingested papers such as `2607.*`.
- This is acceptable for the current product direction.
- Search should use all papers currently present in the KB rather than enforcing a June-only filter.

Cost checkpoint:
- August 2026 month-to-date AWS cost observed: about `$1.04`.
- Main AgentCore/KB cost driver was Knowledge Base storage.
- Observed retrieval usage:
  - 6 queries → `$0.006`
  - roughly `$0.001/query` at the observed development usage level.
- Current product path does not add a second Bedrock generation LLM.
- ChatGPT remains the synthesis/reasoning layer:
  User → ChatGPT → Cognito → AgentCore Runtime → MCP → Bedrock KB → results → ChatGPT synthesis

Current checkpoint:
- Retrieval relevance looks good across transformer attention, RAG, GNN, hallucination, and diffusion queries.
- Duplicate-paper issue is fixed.
- Do not spend more time on month/year filtering or extra retrieval tuning unless evidence shows it is needed.

Next recommended step:
Continue V1 product work from the current ChatGPT + MCP architecture, focusing only on required user-facing improvements rather than unnecessary infrastructure expansion.

## Live AgentCore MCP V4 validation milestone

Completed on feature branch `feature/agentcore-runtime`.

Deployment:
- MCP image built from commit:
  `0a81ac1e2ef8aced76712996bf53b2e36bf97c01`
- ECR repository:
  `arxiv-mcp-dev`
- Image digest:
  `sha256:fa44c47fd8262a65af5cb926f570138ae28c3074c1317c092c2a594c30850d0e`
- AgentCore runtime:
  `arxiv_mcp_dev-gZXNL0AOF2`
- Runtime version:
  `4`
- Runtime status:
  `READY`

Live ChatGPT validation:
- ChatGPT successfully called the connected `arXiv Research Assistant`.
- Query requested 5 papers about transformer attention.
- MCP returned exactly 5 results.
- All 5 returned papers were unique after the new paper-ID deduplication logic.
- Each result exposed a public `arxiv_url`.
- ChatGPT successfully rendered working arXiv links for all papers.

Validated live architecture:

User
→ ChatGPT
→ Cognito OAuth/JWT
→ AgentCore Runtime v4
→ MCP `search_papers`
→ Bedrock Knowledge Base
→ unique research papers
→ ChatGPT response

Current MCP result behavior:
- searches the full set of papers currently indexed in the KB
- retrieves extra candidate chunks internally
- deduplicates by `paper_id`
- returns requested number of unique papers when enough candidates exist
- exposes both relevant passage and public arXiv URL

Current V1 direction:
- Keep ChatGPT as the synthesis/reasoning LLM.
- Do not add a separate Bedrock generation LLM for the ChatGPT product path.
- Next product goal is to make research questions produce consistent multi-paper synthesized answers with inline paper citations, rather than only lists of search results.

## Live multi-paper research synthesis validation

Validated through the deployed ChatGPT `arXiv Research Assistant`.

Test question:
"What are the main approaches researchers are using to improve transformer attention efficiency?"

Observed behavior:
- ChatGPT called MCP `search_papers`.
- MCP retrieved relevant evidence from the Bedrock Knowledge Base.
- ChatGPT synthesized findings across multiple papers rather than only listing search results.
- The response grouped findings into research themes including sparse attention, linear/low-rank attention, I/O-efficient attention, KV-cache optimization, and hardware-aware inference.
- Major claims were supported with arXiv paper IDs and public arXiv links.

Conclusion:
- Multi-paper research synthesis is already functional in the current ChatGPT-based architecture.
- Do not build a second synthesis LLM for this path.
- ChatGPT remains the reasoning/synthesis layer.
- Future work should focus on product distribution, user testing, UX, and production hardening rather than duplicating synthesis functionality.

External testing direction:
- Current remote MCP backend can support beta testers.
- Tester access will require an intentional Cognito/account distribution strategy.
- Public ChatGPT distribution can later use OpenAI's app/plugin submission flow.
- A standalone web UI remains an option for broader product testing.

---

## AgentCore feature integration checkpoint - 2026-08-30

Pull request:

`#1` - `Add AgentCore MCP research integration`

Merge commit:

`7a73184f54d1011e22c2c775a47fd4cef6b29d8b`

The AgentCore/MCP feature work is now merged into `main`.

The merged source includes:

- stable product-facing research citations
- paper-ID citation prompts
- unique-paper MCP retrieval semantics
- public arXiv links
- tests for the FastAPI and Bedrock service paths
- fail-fast citation validation before optional answer generation

Validation:

- local test suite: 42 passed
- Ruff: passed
- pull request CI: passed
- post-merge `main` workflow: passed

The post-merge workflow deployed the ingestion image and existing
CloudFormation stacks because the current CI workflow promotes every push
to `main`. It did not start an arXiv ingestion run.

The AgentCore MCP runtime was not redeployed by this workflow. Its current
validated runtime and image state remain the V4 deployment recorded above.

## Standalone website direction

The next product milestone is a backend-first standalone research website.

Implementation order:

1. define the minimal website API contract
2. extract and harden a shared retrieval service
3. implement retrieval, synthesis, and citation validation
4. validate the complete backend path end-to-end
5. build the frontend only after the backend contract is proven

Target architecture:

User browser
→ authenticated website API
→ shared paper retrieval service
→ Amazon Bedrock Knowledge Base
→ server-side synthesis
→ validated paper citations
→ website response

The existing ChatGPT product path remains unchanged:

User
→ ChatGPT
→ Cognito OAuth/JWT
→ AgentCore Runtime
→ MCP `search_papers`
→ Bedrock Knowledge Base
→ ChatGPT synthesis

Do not add a second generation model to the ChatGPT path.

A server-side generation model is justified for the standalone website
because the website does not have ChatGPT as its synthesis layer. Select
the model only after evaluating grounding quality, latency, and cost.

As the next refactoring milestone, the existing MCP retrieval behavior
should be extracted into a shared retrieval service and reused by both
the MCP and website adapters.

Immediate next step:

The target V1 public website API contract is approved at:

`docs/website-api-contract.md`

The contract defines the request, success response, citation invariants,
authentication expectations, public error behavior, response headers,
retry behavior, non-goals, acceptance criteria, and versioning policy.

The website endpoint does not exist yet. Current retrieval orchestration
remains inside the MCP adapter.

Next, extract the existing MCP retrieval behavior into a typed shared
`PaperRetrievalService`. The service should depend on a small
retrieval backend Protocol rather than directly on the legacy
`BedrockKnowledgeBaseService` type. The existing Bedrock service may satisfy
that interface initially.

Begin with a failing service-level test for candidate over-fetching,
paper-ID deduplication, rank preservation, and unique-paper limiting. Do not
implement the website endpoint or synthesis path during this extraction.

---

## Milestone 2 retrieval extraction continuation checkpoint - 2026-08-30

### Active milestone

Extract the existing retrieval orchestration from the MCP adapter into a
typed shared `PaperRetrievalService` without changing public MCP behavior.

This milestone is in progress. It is not complete.

### Completed and committed state

- AgentCore/MCP feature PR `#1` was merged into `main` at commit
  `7a73184f54d1011e22c2c775a47fd4cef6b29d8b`.
- The backend-first website roadmap was committed as `e81944b`.
- The target V1 website API contract was approved, recorded at
  `docs/website-api-contract.md`, committed as `bc1f261`, and pushed to
  `origin/feature/website-api-contract`.
- The approved contract is frozen in scope. The website endpoint does not
  exist yet.
- The current MCP retrieval implementation was inspected and the smallest
  extraction boundary was approved.

### Existing implementation that remains unchanged

`src/arxiv_pipeline/mcp/server.py` still owns all current MCP retrieval
orchestration:

- MCP query and `top_k` validation
- candidate over-fetching with `min(top_k * 3, 20)`
- calling `BedrockKnowledgeBaseService.retrieve()`
- raw Bedrock result normalization
- paper-ID deduplication
- rank preservation and unique-paper limiting
- construction of `SearchPapersResponse`

`src/arxiv_pipeline/mcp/models.py` still owns the public MCP
`PaperSearchResult` and `SearchPapersResponse` transport models.

`src/arxiv_pipeline/api/bedrock_service.py` still provides the existing raw
Knowledge Base `retrieve()` method and the separate experimental `/ask`
synthesis path. It was not modified during the extraction work.

### Partially implemented, uncommitted work

The following files are new and untracked:

- `src/arxiv_pipeline/retrieval/__init__.py`
  - contains only the shared retrieval package docstring
- `src/arxiv_pipeline/retrieval/models.py`
  - adds the transport-neutral Pydantic `RetrievedPaper` model
  - fields: `paper_id`, `archive_id`, `year`, `month`, `passage`,
    `arxiv_url`, `source_uri`, and `score`
- `src/arxiv_pipeline/retrieval/service.py`
  - adds the structural `RetrievalBackend` Protocol
  - Protocol method:
    `retrieve(question, number_of_results) -> list[dict[str, Any]]`
  - adds the `PaperRetrievalService` constructor accepting that Protocol
  - `PaperRetrievalService.search()` is intentionally incomplete and
    currently raises `NotImplementedError`
- `tests/unit/test_retrieval_service.py`
  - adds the first service-level TDD test
  - requests 3 unique papers
  - expects 9 candidate chunks to be requested
  - expects duplicate paper IDs to be removed
  - expects original Bedrock ranking to be preserved
  - expects the first/highest-ranked duplicate passage to be retained
  - expects typed `RetrievedPaper` results

No retrieval file or test above is staged, committed, or pushed.

This handoff checkpoint is also an unstaged modification. Do not commit it
automatically.

### Design decisions

- Use a small `RetrievalBackend` Protocol instead of depending directly on
  the legacy `BedrockKnowledgeBaseService` type. Python structural typing
  lets the existing service satisfy the interface initially without
  inheritance or immediate legacy refactoring.
- Keep shared retrieval models separate from MCP transport models. The
  internal model uses `passage`; the MCP adapter will later map it to its
  existing public `text` field.
- Keep `source_uri` and `score` available internally to preserve current MCP
  compatibility. The website V1 adapter must not expose them.
- The shared service should own candidate over-fetching, raw-result
  normalization, paper-ID deduplication, rank preservation, and unique-paper
  limiting.
- MCP and website adapters should continue to own their public parameter
  names, validation limits, response models, and error translation.
- Do not refactor synthesis, `/ask`, boto3 client construction, AWS timeouts,
  or retry configuration in the first behavior-preserving extraction step.

Rejected boundaries:

- moving only result normalization, because over-fetching and deduplication
  would remain trapped in MCP
- moving the entire MCP tool, because that would couple the shared layer to
  MCP validation and response types
- refactoring retrieval and synthesis together, because that violates the
  approved milestone order and increases regression risk

### Current validation state

Before the uncommitted retrieval work, the stable suite had 42 passing tests
and Ruff was clean.

Current focused test:

`python -m pytest -q tests/unit/test_retrieval_service.py`

Result:

- 1 failed in 0.08s
- failure occurs at `PaperRetrievalService.search()`
- exact cause: intentional `NotImplementedError`

Current full suite:

`python -m pytest -q`

Result:

- 42 passed
- 1 failed
- 5 existing PyMuPDF/SWIG deprecation warnings
- completed in 1.19s
- the only failure is the intentional retrieval-service red test

Current lint check:

`ruff check src/arxiv_pipeline/retrieval tests/unit/test_retrieval_service.py`

Result:

- all checks passed

The new retrieval behavior has not passed a test yet. Do not describe the
shared retrieval service as implemented or complete.

### Git state at checkpoint

Current branch:

`feature/website-api-contract`

Upstream:

`origin/feature/website-api-contract`

Current HEAD:

`bc1f261` - `define website API contract`

Before this checkpoint edit, Git reported exactly four untracked files:

- `src/arxiv_pipeline/retrieval/__init__.py`
- `src/arxiv_pipeline/retrieval/models.py`
- `src/arxiv_pipeline/retrieval/service.py`
- `tests/unit/test_retrieval_service.py`

After this checkpoint edit, `docs/project-handoff.md` is additionally
modified and unstaged. Nothing is staged. The retrieval work and checkpoint
are not committed or pushed.

Preserve the older `mcp-api-work-in-progress` Git stash. Do not blindly pop
or delete it.

### Do not change accidentally

- Do not expand or implement beyond the approved V1 website API contract.
- Do not implement the website endpoint, synthesis path, or frontend yet.
- Do not modify the MCP public request or response schema during the first
  extraction step.
- Do not make the shared service depend directly on the legacy Bedrock
  service type; retain the Protocol boundary.
- Do not remove MCP `source_uri` or `score` compatibility during extraction.
- Do not add a second generation model to the ChatGPT MCP path.
- Do not start the frozen arXiv backfill or mutate AWS resources.
- Do not modify `AGENTS.md`; no new permanent repository rule was established.

### Exact next smallest implementation step

Implement only enough of `PaperRetrievalService.search()` and private raw
result normalization in `src/arxiv_pipeline/retrieval/service.py` to satisfy
the existing failing test:

1. compute `candidate_count = min(max_papers * 3, 20)`
2. call `self._backend.retrieve()` with the query and candidate count
3. normalize each raw result into `RetrievedPaper`
4. require and normalize `paper_id`
5. read passage text from `content.text`
6. construct `https://arxiv.org/abs/{paper_id}`
7. preserve optional archive, year, month, source URI, and score data
8. deduplicate by `paper_id`, keeping the first/highest-ranked result
9. preserve retrieval order
10. stop after `max_papers` unique papers

Do not modify `src/arxiv_pipeline/mcp/server.py` in this next step.

Expected immediate result:

- `python -m pytest -q tests/unit/test_retrieval_service.py` passes 1 test
- `python -m pytest -q` passes 43 tests
- Ruff remains clean

Only after the service-level test is green should the MCP adapter be changed
to delegate to the shared service, with existing MCP compatibility tests
kept green.

---

## Milestone 2 shared retrieval extraction completed - 2026-08-30

### Status

Milestone 2 is complete in the current working tree.

Reusable retrieval orchestration has been extracted from the MCP adapter into
the shared `PaperRetrievalService`.

Current flow:

ChatGPT
→ MCP `search_papers`
→ `PaperRetrievalService`
→ `BedrockKnowledgeBaseService.retrieve()`
→ Amazon Bedrock Knowledge Base

The future website API will reuse the same `PaperRetrievalService`.

### Shared retrieval implementation

New package:

`src/arxiv_pipeline/retrieval/`

It contains:

- `RetrievedPaper`, a transport-neutral internal paper model
- `RetrievalBackend`, a Protocol describing the retrieval dependency
- `PaperRetrievalService`

`PaperRetrievalService.search()` now owns:

- candidate over-fetching with `min(max_papers * 3, 20)`
- raw backend retrieval
- Bedrock-result normalization
- required `paper_id` validation
- arXiv URL construction
- deduplication by `paper_id`
- retention of the first/highest-ranked duplicate passage
- Bedrock rank-order preservation
- unique-paper limiting

The service depends on the `RetrievalBackend` Protocol rather than directly
on the legacy `BedrockKnowledgeBaseService` type.

### MCP integration

`src/arxiv_pipeline/mcp/server.py` now delegates reusable retrieval behavior
to `PaperRetrievalService`.

MCP continues to own:

- query validation
- `top_k` naming and limits
- MCP public response models
- conversion of internal `passage` to MCP `text`

The MCP public request and response schema did not change.

Existing MCP `source_uri` and `score` compatibility is preserved.

### Test isolation

Both the cached Bedrock service and cached shared retrieval service are
cleared between MCP unit tests to prevent dependency state leaking between
tests.

### Validation

Shared retrieval focused test:

`python -m pytest -q tests/unit/test_retrieval_service.py`

Result:

`1 passed`

MCP focused suite:

`python -m pytest -q tests/unit/test_mcp_server.py`

Result:

`8 passed`

Full suite:

`python -m pytest -q`

Result:

`44 passed, 5 warnings`

The five warnings are existing PyMuPDF/SWIG deprecation warnings.

Ruff validation across the changed MCP, retrieval, and test files:

`All checks passed!`

### Scope intentionally unchanged

This milestone did not add or change:

- website `/api/v1/research`
- website synthesis
- frontend
- `/ask`
- AWS infrastructure
- AgentCore deployment
- retrieval timeout/retry configuration
- the frozen V1 website API contract
- the frozen arXiv corpus

Preserve the older `mcp-api-work-in-progress` Git stash.

### Next milestone

Harden the shared retrieval path before implementing the website endpoint.

Next work:

1. explicit connection/read timeout behavior
2. bounded AWS retries
3. typed retrieval exceptions
4. safe throttling/unavailable-dependency handling
5. malformed retrieval-result validation
6. failure-path unit tests

Do not begin website synthesis or frontend implementation until retrieval
hardening is complete and validated.

---

## Retrieval hardening milestone completed - 2026-08-31

### Status

The shared retrieval path has been hardened and validated.

### PaperRetrievalService hardening

`PaperRetrievalService` now provides controlled application-level failures.

Added:

- `RetrievalError`
  - base exception for retrieval failures
- `RetrievalUnavailableError`
  - temporary dependency failure
- `MalformedRetrievalResultError`
  - invalid backend result shape

Malformed result validation now covers:

- metadata must be a dictionary
- content must be a dictionary
- location must be a dictionary
- s3Location must be a dictionary
- paper_id must exist
- paper_id must be a string

Raw backend exceptions are wrapped in:

`RetrievalError("paper retrieval failed")`

This prevents low-level backend exceptions from leaking directly to future
API clients.

### Bedrock client hardening

`BedrockKnowledgeBaseService` now creates boto3 clients with explicit
`botocore.config.Config` settings:

- connect timeout: 3 seconds
- read timeout: 10 seconds
- retry mode: standard
- bounded retry attempts: 3

The same configuration is used for the Bedrock Agent Runtime retrieval client
and the optional Bedrock Runtime generation client.

### Temporary AWS dependency failures

Knowledge Base retrieval now translates these AWS errors into
`RetrievalUnavailableError`:

- `ThrottlingException`
- `ServiceUnavailableException`

Other unexpected `ClientError` values continue to propagate instead of being
silently misclassified.

The future website API can translate `RetrievalUnavailableError` into the
approved:

`503 RESEARCH_UNAVAILABLE`

response.

### Validation

Focused retrieval-service tests cover:

- successful over-fetching and ranked unique-paper retrieval
- malformed metadata
- malformed content
- malformed location
- malformed s3Location
- missing paper_id
- invalid paper_id type
- backend failure wrapping

Focused Bedrock tests cover:

- existing `/ask` citation normalization
- paper-ID validation
- citation context generation
- timeout/retry client configuration
- throttling translation
- service-unavailable translation

Final full suite:

`python -m pytest -q`

Result:

`54 passed, 5 warnings in 5.05s`

The five warnings are the existing SWIG/PyMuPDF deprecation warnings.

Final lint:

`ruff check src tests`

Result:

`All checks passed!`

### Infrastructure state

No AWS resources were changed or deployed during this milestone.

The frozen arXiv backfill was not started.

### Next milestone

Implement the approved V1 website backend endpoint:

`POST /api/v1/research`

The implementation must follow:

`docs/website-api-contract.md`

The first website API milestone should focus on:

1. request and response models
2. strict input validation
3. stable request IDs
4. authentication boundary
5. shared `PaperRetrievalService` invocation
6. approved error-code translation
7. no synthesis yet unless explicitly entering the synthesis sub-milestone
8. contract-level unit tests

Do not duplicate retrieval logic inside the website API.

---

## Website API retrieval-only milestone completed - 2026-08-31

### Status

The first version of the website research endpoint has been implemented and
validated.

Endpoint:

`POST /api/v1/research`

This milestone intentionally implements retrieval only. Website synthesis has
not been added yet.

### Website API models

Added:

- `ResearchRequest`
- `WebsiteCitation`
- `ResearchResponse`

`ResearchRequest` follows the approved V1 contract:

- question is trimmed
- question length is 3 through 2000 characters
- `max_papers` defaults to 5
- `max_papers` must be a strict integer from 1 through 10
- strings, floats, booleans, null, and out-of-range values are rejected
- unknown request fields are rejected

`WebsiteCitation` exposes only:

- `paper_id`
- `arxiv_url`
- `passage`

Internal fields such as `source_uri`, `score`, archive information, and raw
Bedrock metadata are not exposed by the website response model.

### Website endpoint

`src/arxiv_pipeline/api/main.py` now includes a cached
`get_retrieval_service()` factory.

The service uses:

`PaperRetrievalService(backend=get_bedrock_service())`

The new `/api/v1/research` endpoint:

1. accepts `ResearchRequest`
2. generates a request ID
3. delegates retrieval to `PaperRetrievalService`
4. maps `RetrievedPaper` objects into website-safe citations
5. returns `ResearchResponse`

The endpoint does not duplicate retrieval logic.

Current answer text is intentionally temporary:

`Synthesis is not implemented yet.`

This placeholder will be replaced during the website synthesis milestone.

### Response headers

The endpoint now returns:

- `X-Request-ID`
  - matches `request_id` in the response body
- `Cache-Control: no-store`

### Existing API behavior

The experimental `/ask` endpoint remains unchanged.

No synthesis refactor was performed.

### Validation

Website API focused tests:

`python -m pytest -q tests/unit/test_api.py`

Result:

`13 passed`

Final full suite:

`python -m pytest -q`

Result:

`63 passed, 5 warnings in 5.16s`

The five warnings are the existing SWIG/PyMuPDF deprecation warnings.

Final lint:

`ruff check src tests`

Result:

`All checks passed!`

### Infrastructure state

No AWS resources were changed or deployed during this milestone.

### Next milestone

Finish the production API contract around `/api/v1/research`.

Next work should cover:

1. stable public error response model
2. `RetrievalUnavailableError` -> `503 RESEARCH_UNAVAILABLE`
3. malformed retrieval failure translation
4. generic internal failure translation
5. authentication boundary
6. contract-level error tests
7. no-evidence behavior

After the API boundary is complete, proceed to website-only synthesis and
citation validation.

---

## Website API authentication boundary completed - 2026-09-01

### Status

The production API boundary for `POST /api/v1/research` is now implemented
and validated through the authentication layer.

Website synthesis is still intentionally not implemented.

### Stable public error behavior

Added shared public API error models:

- `ErrorDetail`
- `ErrorResponse`

The website research endpoint now returns controlled public errors without
leaking internal AWS, Python, JWT, or retrieval details.

Implemented mappings:

- retrieval temporarily unavailable
  -> HTTP 503
  -> `RESEARCH_UNAVAILABLE`

- malformed retrieval dependency result
  -> HTTP 503
  -> `RESEARCH_UNAVAILABLE`

- unexpected internal failure
  -> HTTP 500
  -> `INTERNAL_ERROR`

All error responses include a request ID and use:

- `X-Request-ID`
- `Cache-Control: no-store`

### No-evidence behavior

When retrieval returns zero papers:

- HTTP 200 is returned
- citations are empty
- the API clearly states that insufficient research evidence was found

No answer is invented.

### Authentication boundary

`POST /api/v1/research` now requires:

`Authorization: Bearer <access-token>`

Missing or malformed Bearer headers return:

- HTTP 401
- `AUTHENTICATION_REQUIRED`

Retrieval is not invoked until authentication succeeds.

### Cognito access-token verification

Added:

`src/arxiv_pipeline/api/auth.py`

The verifier uses PyJWT and Cognito JWKS.

Current validation checks:

- JWT signature
- issuer
- expiration through PyJWT validation
- `token_use == "access"`
- `client_id == COGNITO_APP_CLIENT_ID`

Cognito ID tokens are explicitly rejected.

Tokens issued for another app client are explicitly rejected.

Expired or otherwise invalid JWTs become controlled `AuthenticationError`
failures.

The endpoint maps `AuthenticationError` to:

- HTTP 401
- `AUTHENTICATION_REQUIRED`

No token contents, claims, Cognito identifiers, or validation internals are
returned to the caller.

### Configuration

The website auth verifier expects:

- `AWS_REGION`
- `COGNITO_USER_POOL_ID`
- `COGNITO_APP_CLIENT_ID`

The existing MCP Cognito user pool may be reused initially, but the website
should receive its own Cognito app client rather than reusing the ChatGPT
OAuth client.

PyJWT is now explicitly declared in `requirements-api.txt`:

`PyJWT[crypto]>=2.10,<3`

### Testing

Auth verifier tests cover:

- valid access token
- Cognito ID token rejection
- wrong app-client rejection
- expired/invalid JWT rejection

Website API tests cover:

- success path
- request validation
- safe public citations
- request ID behavior
- unavailable retrieval
- malformed retrieval result
- internal error translation
- no-evidence behavior
- missing Bearer token
- malformed Authorization headers
- invalid access token
- retrieval blocked before authentication succeeds

Final full suite:

`python -m pytest -q`

Result:

`76 passed, 5 warnings`

The five warnings are the existing SWIG/PyMuPDF deprecation warnings.

Final lint:

`ruff check src tests`

Result:

`All checks passed!`

### Infrastructure state

No AWS resources were changed during this milestone.

A dedicated Cognito website app client has not yet been created.

### Next milestone

Implement website-only synthesis.

Target flow:

Browser
-> `/api/v1/research`
-> Cognito authentication
-> `PaperRetrievalService`
-> Bedrock Knowledge Base
-> retrieved paper evidence
-> `SynthesisService`
-> Bedrock foundation model
-> citation validation
-> grounded website response

The synthesis milestone should:

1. define a transport-neutral synthesis service
2. evaluate/select the Bedrock generation model
3. build grounded prompts from retrieved evidence
4. require inline `[paper_id]` citations
5. validate every generated citation
6. reject unsupported citations
7. preserve the existing no-evidence behavior
8. add focused unit tests before wiring synthesis into the endpoint

Do not add a second generation model to the ChatGPT/MCP path.

---

## Website synthesis foundation completed - 2026-09-01

### Status

The first production website synthesis foundation is implemented and tested.

This milestone does not yet call a live Bedrock model from
`POST /api/v1/research`.

### New synthesis package

Added:

`src/arxiv_pipeline/synthesis/`

with:

- `models.py`
- `service.py`
- `bedrock_backend.py`

### SynthesisResult

Added the internal `SynthesisResult` model.

It contains:

- `answer`
- `cited_papers`

`cited_papers` contains only retrieved papers actually referenced by the
generated answer.

### Citation validation

`SynthesisService.validate_answer()` now enforces core website citation
invariants.

Current behavior:

- recognizes exact bracketed paper citations
- preserves citation order by first appearance in the generated answer
- removes repeated citations from the public citation list
- excludes retrieved papers that were not cited
- rejects citations for papers that were not retrieved
- rejects an answer with no citations when retrieved evidence exists

Unsupported or unsafe citation output raises:

`CitationValidationError`

### Generation abstraction

Added the transport-neutral `GenerationBackend` Protocol:

`generate(question, papers) -> str`

`SynthesisService.synthesize()`:

1. delegates answer generation to the configured backend
2. receives generated text
3. validates citations against retrieved papers
4. returns a validated `SynthesisResult`

This keeps synthesis orchestration independent of boto3 and a specific
Bedrock model implementation.

### Bedrock generation backend

Added:

`BedrockGenerationBackend`

It:

- accepts an injected Bedrock Runtime client
- accepts a configured model ID
- constructs a grounded prompt from `RetrievedPaper` evidence
- requires exact `[paper_id]` citations
- instructs the model to use only supplied evidence
- uses the Bedrock Converse API
- extracts generated text from the model response
- rejects a model response containing no text

The backend is currently isolated from the website endpoint and has not yet
been exercised against a live Bedrock model.

### Validation

Focused synthesis tests:

`python -m pytest -q tests/unit/test_synthesis_service.py tests/unit/test_bedrock_generation_backend.py`

Result:

`6 passed`

Focused Ruff validation passed.

### Infrastructure state

No AWS resources were changed during this milestone.

No Bedrock generation model was selected or invoked live.

The ChatGPT/MCP path remains unchanged and does not receive an additional
generation model.

### Next milestone

Harden and integrate website synthesis.

Next work:

1. define typed synthesis/generation dependency failures
2. handle Bedrock throttling, timeout, service-unavailable, and malformed
   model responses
3. evaluate/select the V1 Bedrock generation model
4. configure the Bedrock Runtime client
5. create the synthesis service factory
6. wire retrieval -> synthesis into `POST /api/v1/research`
7. map citation-validation or generation failure to
   `503 RESEARCH_UNAVAILABLE`
8. return only citations actually referenced by the validated answer
9. preserve existing no-evidence behavior
10. run a real backend end-to-end test

Do not modify the ChatGPT/MCP synthesis behavior.

---

## Website synthesis wired into research API - 2026-09-02

### Status

The website research endpoint now performs real synthesis after shared
Bedrock Knowledge Base retrieval.

`POST /api/v1/research` no longer returns the placeholder:

`Synthesis is not implemented yet.`

The website path is now:

Browser/API request
→ Cognito access-token validation
→ PaperRetrievalService
→ Bedrock Knowledge Base
→ SynthesisService
→ BedrockGenerationBackend
→ citation validation
→ ResearchResponse

### Bedrock synthesis model configuration

Added cached `get_synthesis_service()` wiring.

Current configuration:

- region from `AWS_REGION`
- model from `BEDROCK_SYNTHESIS_MODEL_ID`
- development default: `amazon.nova-lite-v1:0`
- Bedrock Runtime client uses:
  - 3 second connect timeout
  - 10 second read timeout
  - standard retries
  - maximum 3 attempts

The model is configuration-driven rather than embedded in synthesis
business logic.

A real read/inference test against Amazon Bedrock succeeded with
`amazon.nova-lite-v1:0`.

### Research endpoint synthesis

When retrieval returns evidence, `/api/v1/research` now:

1. passes the retrieved `RetrievedPaper` objects to `SynthesisService`
2. generates an answer through the configured Bedrock backend
3. validates model citations
4. returns the generated answer
5. exposes only papers actually cited by the answer

Retrieved but uncited papers remain internal and are not returned in the
public citation list.

The existing no-evidence behavior is unchanged:

- HTTP 200
- explicit insufficient-evidence answer
- empty citations
- no model generation call required for that path

### Generation failure hardening

Added typed synthesis errors:

- `SynthesisError`
- `SynthesisUnavailableError`
- `CitationValidationError`

Bedrock generation now translates temporary generation failures including:

- `ThrottlingException`
- `ServiceUnavailableException`

into `SynthesisUnavailableError`.

A Bedrock response containing no usable text is also treated as a typed
synthesis-unavailable failure rather than leaking a generic RuntimeError.

### Public API failure behavior

The research endpoint now maps:

- `SynthesisUnavailableError`
- `CitationValidationError`

to:

- HTTP 503
- `RESEARCH_UNAVAILABLE`
- generic public message
- no internal Bedrock or citation-validation details exposed

`X-Request-ID` and `Cache-Control: no-store` remain present.

### Validation

Focused API suite:

- 26 passed

Full project suite:

- 89 passed
- 5 existing SWIG/PyMuPDF deprecation warnings

Ruff:

- clean

### AWS changes

No infrastructure stack changes were made during this milestone.

A small direct Bedrock Runtime inference call was used only to confirm that
`amazon.nova-lite-v1:0` can be invoked successfully from the current AWS
account/profile.

### Next

1. tighten citation parsing so ordinary bracketed text is not accidentally
   treated as a paper citation
2. run a real end-to-end `/api/v1/research` request using KB retrieval and
   Bedrock synthesis together
3. finish remaining stable API error-contract behavior
4. create/configure the website-specific Cognito app client
5. add deployment IAM/environment configuration for website synthesis
6. continue toward frontend/private beta

---

## Website citation parsing tightened - 2026-09-02

### Status

Citation parsing in `SynthesisService.validate_answer()` now recognizes only
arXiv-style citation markers instead of treating all bracketed text as a
citation.

Examples recognized:

- `[2606.11111]`
- `[1234.5678]`
- versioned IDs such as `[2606.11111v2]`

Ordinary bracketed prose such as `[note]` is ignored and no longer causes a
false `CitationValidationError`.

### Why this matters

The previous parser used a broad bracket matcher:

`[anything]`

That could incorrectly interpret normal prose as a research citation and turn
an otherwise valid generated answer into `RESEARCH_UNAVAILABLE`.

The parser is now aligned with the website citation contract, which expects
inline arXiv paper IDs.

### Validation

Focused synthesis service tests:

- 5 passed

### Next

1. run the full project test suite and Ruff
2. perform a real end-to-end `/api/v1/research` request:
   - Cognito authentication
   - Bedrock Knowledge Base retrieval
   - Nova Lite synthesis
   - citation validation
   - final `ResearchResponse`

---

## Real website research API E2E proven - 2026-09-02

### Status

The standalone website backend research path has now been validated end to end
against real AWS services.

Successful path:

Cognito access token
→ FastAPI `POST /api/v1/research`
→ Cognito JWT verification
→ shared `PaperRetrievalService`
→ Amazon Bedrock Knowledge Base
→ `SynthesisService`
→ `BedrockGenerationBackend`
→ Amazon Nova Lite
→ citation validation
→ `ResearchResponse`

### Real test question

`What approaches improve transformer attention efficiency?`

Configuration:

- region: `us-east-1`
- Knowledge Base: `L5V7IRHDAG`
- synthesis model: `amazon.nova-lite-v1:0`
- max papers: 5
- Cognito terminal development client used for the local E2E

The request returned HTTP 200 with:

- a real synthesized multi-paper research answer
- validated inline arXiv citations
- four public citation objects
- public arXiv links
- retrieved evidence passages

Returned cited paper IDs included:

- `2606.02836`
- `2606.04833`
- `2606.04302`
- `2606.03569`

This proves the complete website RAG backend works with real AWS retrieval and
generation rather than mocks or placeholder synthesis.

### Local Cognito verification note

Local Python initially failed while fetching Cognito JWKS with:

`SSL: CERTIFICATE_VERIFY_FAILED`

The Cognito token itself was confirmed valid.

For local development, installing `certifi` and setting:

`SSL_CERT_FILE=$(python -m certifi)`

allowed PyJWT's JWKS client to verify the Cognito access token successfully.

This was a local Python certificate-chain issue, not an AWS Cognito
configuration failure.

No production authentication bypass was introduced.

### Citation UX observation

The generated answer correctly used website arXiv citations such as
`[2606.02836]`.

However, retrieved research passages can themselves contain paper-local
reference markers such as `[7]`, `[19]`, and `[21]`. Nova may reproduce those
markers in generated prose.

The current citation validator correctly ignores these because it recognizes
only arXiv-style IDs, but they could still be confusing in the website UI.

A future hardening step should ensure the final public answer presents only
the website's canonical `[paper_id]` citation format.

### Next

1. harden public answer citation formatting so source-local references such as
   `[7]` do not appear as ambiguous website citations
2. finish remaining stable API error-contract behavior
3. create the website-specific Cognito app client
4. add production deployment IAM/environment configuration
5. configure CORS for the selected frontend origin
6. build/deploy the frontend and begin private-beta testing

---

## Public citation output hardened - 2026-09-08

### Status

Public synthesized answers now remove source-local numeric reference markers
such as `[7]`, `[19]`, and `[21]` before returning the final response.

Canonical website citations such as `[2606.02836]` remain unchanged and are
still validated against retrieved arXiv paper IDs.

### Why this matters

Retrieved paper passages can contain their own bibliography reference markers.
The model may reproduce those markers in generated prose, which can confuse
users because they look like website citations.

The synthesis layer now removes those source-local numeric markers while
preserving canonical arXiv citation markers.

### Validation

Focused synthesis service tests:

- 6 passed

### Next

1. run full project tests and Ruff
2. commit this backend-hardening milestone
3. begin the minimal frontend so the product can be used visually in a browser

---

## First working research website UI - 2026-09-08

### Status

A local React + TypeScript frontend is now working against the real
`POST /api/v1/research` backend.

The complete browser path has been validated:

Browser
→ React/Vite frontend
→ Vite `/api` development proxy
→ FastAPI
→ Cognito access-token verification
→ PaperRetrievalService
→ Amazon Bedrock Knowledge Base
→ SynthesisService
→ Amazon Nova Lite
→ citation validation
→ browser-rendered research answer and evidence cards

This is the first usable visual version of the standalone arXiv Research
Assistant product.

### Frontend stack

Created a new:

`frontend/`

using:

- React
- TypeScript
- Vite
- react-markdown

The frontend production build succeeds.

Local development currently uses:

- frontend: `http://localhost:5173`
- backend: `http://127.0.0.1:8001`

Vite proxies:

`/api/*`

to the local FastAPI backend, avoiding the need for CORS configuration during
local development.

### Current UI

The frontend currently provides:

- research-question textarea
- configurable `max_papers`
- Research button
- loading state
- safe API error display
- synthesized research answer
- supporting-source count
- evidence cards
- public arXiv paper links
- responsive layout
- Markdown rendering for generated answers

### Local authentication

The first local frontend uses a temporary Cognito access-token input.

The token:

- exists only in React component state
- is not stored in localStorage
- is intended only for development

This will be replaced by a real Cognito login flow before deployment/private
beta.

### Real browser E2E

A real browser research request successfully returned a synthesized answer for:

`What approaches improve transformer attention efficiency?`

The UI rendered:

- a grounded multi-paper answer
- four cited research papers
- validated canonical arXiv citations
- retrieved evidence passages
- clickable arXiv links

This proves that the complete browser-to-AWS research path works end to end.

### Citation behavior

The previous public-answer hardening is visible in the frontend:

source-local numeric markers such as:

- `[7]`
- `[19]`
- `[21]`

are removed from synthesized public answers.

Canonical website citations such as:

`[2606.02836]`

remain intact.

Raw evidence cards may still contain source-local bibliography markers because
they display retrieved paper passages rather than synthesized public prose.

### Local development environment notes

The current Vite release requires Node:

- `^20.19.0`, or
- `>=22.12.0`

The machine also had an obsolete Homebrew Node 21 installation linked against
an older ICU library.

Local frontend development is currently working with:

`node@22`

via:

`/opt/homebrew/opt/node@22/bin`

### Answer-quality observation

The first real browser answers are grounded and correctly cited, but synthesis
is currently more concise than desired for a research-assistant product.

The existing Bedrock synthesis prompt specifies grounding and citation rules
but does not yet explicitly require:

- detailed explanation of each approach
- mechanism / why the approach improves efficiency
- evidence or quantitative findings when available
- limitations and trade-offs
- comparison across papers
- multi-sentence synthesis per major approach

The current generation limit is also:

`maxTokens = 1000`

### Next

1. improve synthesis depth and research-answer quality
2. strengthen the Bedrock prompt to request cross-paper synthesis,
   mechanisms, evidence, and trade-offs
3. evaluate an appropriate larger generation token budget
4. regression-test citation validation after prompt changes
5. finish remaining stable API error-contract behavior
6. replace temporary token input with real website Cognito login
7. deploy backend and frontend for private beta
8. add retrieval/latency/citation-quality evaluation

---

## Research synthesis quality hardened - 2026-09-21

### Status

The website synthesis path now produces substantially deeper, more useful
research answers while preserving deterministic citation safeguards.

The generation prompt was expanded to request:

- explanation of how each major approach works
- why the approach improves efficiency
- quantitative findings when explicitly supported
- limitations and trade-offs when supported
- cross-paper comparison
- 2-4 sentences per major approach
- synthesis across papers instead of passage-by-passage summaries

The Bedrock generation budget was increased from:

`maxTokens = 1000`

to:

`maxTokens = 1600`

### Citation-quality prompt rules

The generation prompt now additionally requires:

- every major approach to include a canonical `[paper_id]` citation
- citations to appear directly after supported claims
- quantitative findings to always be cited
- numerical results not to be inferred, transformed, or combined
- exact metrics and values to be preserved from retrieved evidence
- factual conclusions/comparisons to be supported by citations

### Deterministic validation

`SynthesisService.validate_answer()` now additionally rejects:

- numbered research items without a canonical arXiv citation
- quantitative claims such as percentages or `Nx` values without a
  canonical arXiv citation

Existing validation remains in place for:

- unsupported paper IDs
- generated answers containing no citations
- source-local numeric bibliography markers such as `[7]`, `[19]`, `[21]`

### Browser E2E validation

The research question:

`What approaches improve transformer attention efficiency?`

was retested through the full browser path.

The final answer contained five grounded approaches and four supporting papers:

- `2606.02836`
- `2606.04833`
- `2606.04302`
- `2606.03569`

The previous DistilBERT faithfulness issue was resolved.

The answer now correctly states that the retrieved evidence reports:

- 97% of original performance preserved
- 60% faster runtime

It no longer incorrectly assigns the 60% figure to model-size reduction.

All numbered approaches contained canonical paper citations and the evidence
cards matched the papers cited in the generated answer.

### Known limitation

Current deterministic validation verifies citation format and selected citation
coverage properties, but it does not prove semantic entailment of every
generated sentence against the cited evidence.

Full claim-level faithfulness evaluation should be handled in the later
evaluation milestone rather than by increasingly brittle regular-expression
validation.

### Next

1. finish stable website API error-contract behavior
2. add rate limiting
3. create the dedicated website Cognito app client
4. replace the temporary development token input with real login/logout
5. configure production CORS
6. deploy backend and frontend
7. measure retrieval quality, citation faithfulness, latency, and cost

---

## Website API error contract hardened - 2026-09-21

### Status

The public website research endpoint now has a stable error contract across both
retrieval and synthesis failures.

`POST /api/v1/research` preserves:

- `X-Request-ID` on success and handled failures
- `Cache-Control: no-store`
- sanitized public error responses
- no leakage of internal exception messages

### Failure mapping

Expected research-service failures return:

- HTTP `503`
- error code `RESEARCH_UNAVAILABLE`
- message `Research service is temporarily unavailable.`

This includes controlled retrieval failures, malformed retrieval results,
synthesis availability failures, and citation validation failures.

Unexpected internal failures return:

- HTTP `500`
- error code `INTERNAL_ERROR`
- message `An internal error occurred.`

Unexpected synthesis exceptions are now caught explicitly instead of escaping
through FastAPI/Starlette.

### TDD regression coverage

Added coverage proving that an unexpected synthesis exception:

- returns HTTP `500`
- returns the stable `INTERNAL_ERROR` schema
- includes the request ID
- preserves `Cache-Control: no-store`
- does not expose the internal exception message

### Validation

- focused API tests passed
- full pytest suite passed
- Ruff passed

### Next product-quality work

Before production deployment:

1. add a synthesis guardrail for primary-vs-secondary research attribution
2. build a small retrieval-quality evaluation set
3. diagnose observed retrieval topic drift before deciding whether reranking,
   query rewriting, or retrieval configuration changes are justified

Do not add a reranker solely based on one qualitative failure case; establish a
retrieval baseline first.

---

## Secondary-citation attribution guardrail - 2026-09-21

### Status

The synthesis prompt now explicitly distinguishes evidence support from
primary-source attribution.

Added generation rules:

- do not imply that a retrieved paper originally introduced a method unless the
  provided evidence explicitly supports that attribution
- when a retrieved passage discusses or cites prior work, describe the retrieved
  paper as discussing, reviewing, evaluating, or reporting that prior work

This addresses the failure mode where a retrieved survey or related paper could
support a factual statement about prior work while being incorrectly presented
as the paper that originated that method.

### Scope

This is intentionally a prompt-level grounding guardrail.

No regex or deterministic validator was added because determining whether a
claim is about a paper's own contribution versus cited prior work requires
semantic interpretation.

Full claim-level attribution and entailment evaluation remains part of the
later research-quality evaluation milestone.

### Validation

Added:

- `test_build_prompt_prevents_false_primary_source_attribution`

The new test follows TDD:

- failed before the prompt change
- passed after adding the two attribution rules

### Next step

Build a small retrieval-quality evaluation set and inspect retrieval behavior
before deciding whether reranking, query rewriting, metadata filtering, or other
retrieval changes are justified.

---

## Retrieval-quality baseline tooling and live evaluation - 2026-09-22

### Status

Added a small retrieval-quality evaluation framework without changing production
retrieval behavior.

New evaluation components:

- `src/arxiv_pipeline/evaluation/retrieval.py`
  - builds ranked retrieval evaluation records
- `src/arxiv_pipeline/evaluation/queries.py`
  - defines a fixed five-query baseline set
- `src/arxiv_pipeline/evaluation/runner.py`
  - executes queries through the existing `PaperRetrievalService`
  - writes ranked paper IDs, scores, and passages to JSON
- `src/arxiv_pipeline/evaluation/cli.py`
  - read-only CLI for running the evaluation against the existing Bedrock
    Knowledge Base
- `tests/unit/test_retrieval_evaluation.py`
  - validates ranked record construction
  - validates unique evaluation query IDs
  - validates JSON evaluation output

### Current retrieval architecture

The shared retrieval path remains unchanged:

query
→ Bedrock Knowledge Base semantic retrieval
→ over-fetch up to 3x requested papers, capped at 20
→ preserve Bedrock ranking
→ deduplicate by paper_id
→ return top unique papers

No reranker, query rewriter, or new retrieval dependency has been added.

### Live baseline

The evaluation was run read-only against:

- region: `us-east-1`
- Bedrock Knowledge Base: `L5V7IRHDAG`
- `max_papers=5`

Local diagnostic output was written under `tmp/` and is intentionally not
tracked.

Qualitative findings:

- KV-cache retrieval was strongly aligned with the query.
- Sparse-attention retrieval was strongly aligned with the query.
- Broader attention-efficiency retrieval showed topic drift into general
  Transformer compression/model-efficiency material.
- Long-context retrieval had one very strong result but several loosely related
  Transformer/application results.
- Parameter-efficient inference retrieval was mixed but contained several useful
  results.

These observations are a manual qualitative baseline, not formal retrieval
metrics.

### Engineering conclusion

The current evidence suggests:

- specific technical queries retrieve well
- broader or ambiguous queries are more vulnerable to semantic topic drift

Do not add reranking yet.

The next experiment should compare original queries against controlled refined
queries to determine whether query refinement materially improves retrieval
before adding another model or service.

### Validation

- `99 passed`
- Ruff passed
- no production retrieval behavior changed

### Next step

Run an original-vs-refined retrieval A/B experiment for the broad queries,
starting with:

- transformer attention efficiency
- long-context Transformer efficiency

Then decide whether the appropriate next intervention is:

- query rewriting/refinement
- retrieval configuration tuning
- metadata filtering
- reranking
- or no architecture change

---

## Deterministic retrieval-query refinement wired into shared retrieval - 2026-09-22

### Motivation

Live retrieval evaluation showed that specific technical queries such as KV-cache
and sparse-attention questions retrieved strongly relevant evidence, while broader
queries such as Transformer attention efficiency and long-context efficiency were
more vulnerable to semantic topic drift.

A controlled A/B experiment showed that intent-preserving query refinement
materially improved retrieval relevance for the broad-query failure cases without
requiring a reranker or additional model.

### Implementation

Added:

- `src/arxiv_pipeline/retrieval/query_refinement.py`

The refinement layer currently applies only to two measured broad-query classes:

- Transformer attention-efficiency queries
- Transformer long-context-efficiency queries

Already-specific queries such as KV-cache memory reduction are intentionally
left unchanged.

`PaperRetrievalService.search()` now:

1. receives the original user query
2. derives a retrieval-only query using `refine_retrieval_query()`
3. sends the refined query to the existing retrieval backend
4. preserves all existing ranking, deduplication, validation, and result handling

The refinement is deterministic and does not call an LLM.

### Important separation

The original user question remains the source of truth for synthesis.

Architecture:

user question
→ retrieval refinement
→ Bedrock Knowledge Base retrieval

while independently:

original user question
→ SynthesisService

The API-level test verifies that synthesis receives the original user question,
not the refined retrieval query.

### Validation coverage

Added tests covering:

- broad attention-efficiency queries are refined
- broad long-context-efficiency queries are refined
- specific KV-cache queries remain unchanged
- `PaperRetrievalService` sends the refined query to its backend
- already-specific queries reach the backend unchanged
- synthesis receives the original user question

### Current decision

Do not add a reranker yet.

Current evidence shows deterministic refinement materially improves the measured
broad-query retrieval failures while avoiding another model, service dependency,
latency source, and cost source.

This does not prove retrieval quality is solved globally. The current rules are
deliberately narrow and based only on measured failure cases.

### Next step

Continue production hardening after full validation.

Remaining work includes:

- rate limiting
- dedicated website Cognito app client
- real login/logout flow
- production CORS and deployment/configuration gates
- backend/frontend deployment
- final retrieval/citation/latency/reliability/cost evaluation

---

## Distributed authenticated research rate limiting - 2026-09-23

### Status

Production-grade rate limiting is now implemented for the authenticated website
research API.

`POST /api/v1/research` now rate-limits requests after Cognito access-token
validation and before retrieval or synthesis.

The limiter is keyed by the authenticated Cognito user's `sub` claim rather than
by IP address.

### Architecture

Request path:

Browser
→ FastAPI
→ Cognito access-token validation
→ Cognito `sub`
→ DynamoDB fixed-window rate limiter
→ PaperRetrievalService
→ SynthesisService

The limiter is distributed and therefore works across multiple future API
containers rather than relying on process-local memory.

### Rate-limit implementation

Added:

- `src/arxiv_pipeline/api/rate_limit.py`

The DynamoDB limiter uses an atomic conditional `UpdateItem`.

Current configuration defaults:

- maximum requests: `10`
- window: `60` seconds

Configuration:

- `RESEARCH_RATE_LIMIT_TABLE_NAME`
- `RESEARCH_RATE_LIMIT_MAX_REQUESTS`
- `RESEARCH_RATE_LIMIT_WINDOW_SECONDS`

The quota is configuration-driven and can be tuned independently of the code.

The DynamoDB key format is:

`research:<cognito-sub>:<window-start>`

The fixed-window counter uses an atomic condition so concurrent API instances
cannot independently exceed the same per-user quota.

### API behavior

When the quota is exceeded:

- HTTP status: `429`
- error code: `RATE_LIMIT_EXCEEDED`
- message:
  `Too many research requests. Please try again later.`
- `X-Request-ID` is returned
- `Cache-Control: no-store` is returned
- retrieval is not called
- synthesis is not called

Unexpected rate-limiter backend failures are converted to the existing stable
API boundary:

- HTTP status: `500`
- error code: `INTERNAL_ERROR`
- internal exception details are not returned to the client
- retrieval is not called

### Configuration hardening

Rate-limit configuration fails closed.

The API raises a stable configuration error when:

- `RESEARCH_RATE_LIMIT_TABLE_NAME` is missing
- maximum requests is non-numeric
- window seconds is non-numeric
- maximum requests is zero or negative
- window seconds is zero or negative

### DynamoDB infrastructure

Added `ResearchRateLimitTable` to:

`infrastructure/cloudformation/templates/state.yaml`

Table characteristics:

- table name:
  `${ProjectName}-research-rate-limit-${Environment}`
- partition key:
  `rate_key`
- billing:
  `PAY_PER_REQUEST`
- TTL attribute:
  `expires_at`
- server-side encryption enabled
- CloudFormation outputs expose table name and ARN

TTL is cleanup only.

Correctness does not depend on immediate DynamoDB TTL deletion because each
fixed window uses a distinct partition key.

### State-stack deployment lifecycle

The repository previously contained `state.yaml` and `state-dev.json`, but CI
did not deploy the state stack.

CI now deploys:

`arxiv-state-dev`

from:

`infrastructure/cloudformation/templates/state.yaml`

before the processing stack during main-branch deployment.

This closes the previous infrastructure lifecycle gap for state resources.

### CloudFormation execution-role prerequisite

The live inline policy for:

`arxiv-cloudformation-deploy-dev`

was updated to include:

`dynamodb:UpdateTimeToLive`

under the existing `ManageArxivDynamoDB` statement.

This is required for deployment of the TTL-enabled DynamoDB table.

The local `cloudformation-deploy-policy.json` file is ignored by Git, so the
live IAM role change was applied directly and verified against AWS.

### API deployment boundary

The repository does not yet contain production API ECS infrastructure.

Current CI only builds `Dockerfile.api`; it does not deploy an API ECS task or
service.

Therefore the following wiring is intentionally deferred to the future API
deployment stack:

- API ECS/Fargate task definition
- API task role permission for DynamoDB `UpdateItem`
- `RESEARCH_RATE_LIMIT_TABLE_NAME`
- rate-limit quota environment variables
- ALB/service configuration

Rate-limit IAM/environment configuration should be added to the dedicated API
deployment infrastructure rather than mixed into ingestion infrastructure.

### Tests

Coverage includes:

- request allowed below quota
- atomic DynamoDB counter update
- quota exceeded through conditional-check failure
- unexpected DynamoDB errors propagate from the limiter abstraction
- authenticated Cognito `sub` is used as the rate-limit identity
- `429 RATE_LIMIT_EXCEEDED`
- retrieval and synthesis are skipped when rate limited
- successful requests continue through retrieval and synthesis
- missing table configuration fails closed
- non-positive numeric configuration is rejected
- non-numeric configuration is rejected
- unexpected rate-limiter failure returns stable `500 INTERNAL_ERROR`
- retrieval is not executed after a limiter backend failure

### Validation

Final repository validation:

- `119 passed`
- Ruff passed
- `cfn-lint infrastructure/cloudformation/templates/*.yaml` passed

### Next step

Begin production website authentication.

Next milestone:

1. create a dedicated Cognito website app client
2. replace the temporary access-token input with real login/logout
3. define frontend token/session handling
4. preserve the existing backend Cognito access-token validation
5. then build the production API/frontend deployment infrastructure

---

## Website Cognito browser authentication milestone - 2026-10-04

### Status

Browser-based Cognito authentication for the standalone website is now
functionally working in local development.

The previous temporary manual access-token input has been removed.

Current browser authentication path:

Browser
→ Cognito Managed Login
→ Authorization Code flow with PKCE
→ `/auth/callback`
→ Cognito token endpoint
→ access token stored in browser `sessionStorage`
→ React sends `Authorization: Bearer <access-token>`
→ FastAPI Cognito access-token verification

### Dedicated website Cognito resources

A separate Cognito user pool is used for the standalone website rather than
sharing the existing MCP/ChatGPT authentication client.

Website user pool:

`us-east-1_Eu8jubWKO`

User pool name:

`arxiv-website-dev-users`

Website Cognito domain:

`arxiv-website-dev-559050237716.auth.us-east-1.amazoncognito.com`

Website SPA client:

`1vdrv1t7i7edngng9j903vj5r6`

Client name:

`arxiv-website-dev`

Current local callback:

`http://localhost:5173/auth/callback`

Current local logout URI:

`http://localhost:5173/`

The SPA client has no client secret and uses Authorization Code + PKCE.

The dedicated website pool is configured around email-based signup and email
verification.

### Earlier shared-pool attempt

An earlier website client was created in the existing MCP Cognito user pool.

That approach exposed signup/confirmation configuration problems and risked
coupling website authentication changes to the existing AgentCore/ChatGPT
authentication path.

The website was therefore isolated into its own Cognito user pool and client.

Do not reuse the old shared-pool website client for the standalone website.

### Frontend implementation

Added:

`frontend/src/auth.ts`

It implements:

- browser Web Crypto PKCE verifier generation
- SHA-256 PKCE challenge generation
- OAuth state generation and validation
- Cognito authorization redirect
- authorization-code exchange
- access-token storage in `sessionStorage`
- Cognito logout
- cleanup of PKCE verifier/state after successful exchange

`frontend/src/App.tsx` now:

- initializes authentication from `sessionStorage`
- completes the `/auth/callback` flow
- sends the Cognito access token as the Bearer token to `/api/v1/research`
- disables research while unauthenticated
- exposes login/logout controls
- removes the old manual token-entry development flow

`frontend/.env.local` is ignored by Git.

`frontend/.env.example` now points to the dedicated website Cognito domain and
SPA client rather than the older shared MCP Cognito configuration.

### Duplicate callback redemption fix

During local authentication testing, Cognito token exchange returned:

`400 {"error":"invalid_grant"}`

The callback exchange was made single-flight in `frontend/src/auth.ts` so the
same browser callback cannot trigger competing authorization-code exchanges
during the React development lifecycle.

After this change, browser signup/login successfully completed and the
application reached the authenticated state.

### Local browser result

Confirmed in the browser:

- Cognito signup/login completes
- verification/callback completes
- the React application recognizes the authenticated session
- Logout is available
- research requests are sent to the FastAPI backend with the Bearer token

The former browser authentication failure is no longer the current blocker.

### Current Bedrock generation blocker

The authenticated browser research request currently cannot complete because
Bedrock foundation-model generation is not authorized for the AWS account.

Verified independently of the application:

AWS STS:

- current `arxiv-pipeline` profile authenticates successfully

DynamoDB:

- `arxiv-research-rate-limit-dev` is `ACTIVE`

Bedrock Knowledge Base:

- direct retrieval from Knowledge Base `L5V7IRHDAG` succeeds
- managed KB retrieval uses `managedSearchConfiguration`

IAM:

- IAM policy simulation reports `bedrock:InvokeModel` allowed
- IAM policy simulation reports `bedrock:InvokeModelWithResponseStream` allowed

Foundation-model availability:

`amazon.nova-lite-v1:0`
→ `authorizationStatus: NOT_AUTHORIZED`

`amazon.nova-2-lite-v1:0`
→ `authorizationStatus: NOT_AUTHORIZED`

For both models:

- agreement availability is AVAILABLE
- entitlement availability is AVAILABLE
- region availability is AVAILABLE

Direct `bedrock-runtime converse` calls return:

`ValidationException: Operation not allowed`

Therefore the current evidence points to an account/model-level Bedrock
generation authorization restriction rather than a React, FastAPI, Knowledge
Base, DynamoDB, or identity-policy bug.

The exact account-level cause has not been proven.

Do not weaken application authentication or citation validation to work around
this external model-authorization issue.

### Infrastructure state

The dedicated website Cognito pool/domain/client were created manually and are
not yet codified in repository CloudFormation.

The repository still does not contain the final production website API service
stack.

Current CI builds `Dockerfile.api` but does not yet deploy:

- API ECS/Fargate service
- Application Load Balancer
- API task role
- production website environment variables
- frontend S3/CloudFront distribution

The existing rate-limit state table remains deployed.

The CloudFormation deployment role was previously updated live with the
DynamoDB permissions needed by the state stack, including TTL and continuous
backup/PITR lifecycle operations.

### Scope preserved

No full arXiv backfill was started.

`tmp/` remains local/untracked and must not be staged.

The existing ChatGPT/AgentCore MCP product path remains unchanged.

### Next milestone

Build the private-beta deployment path:

1. validate and commit the website authentication checkpoint
2. create dedicated API deployment infrastructure
3. deploy FastAPI on ECS/Fargate
4. configure API IAM and environment variables
5. expose the API through an HTTPS load-balanced endpoint
6. deploy the React frontend through S3/CloudFront
7. add production Cognito callback/logout URLs
8. configure production frontend-to-API routing/CORS
9. run deployed signup/login/logout smoke tests
10. rerun full research E2E after Bedrock generation authorization is restored
11. provide the resulting private-beta URL to testers

---

## Bedrock authorization restored + persistent multi-turn research chat validated — 2026-10-04

### Bedrock generation authorization restored

The prior Bedrock generation blocker is no longer active.

After the account billing issue was addressed, foundation-model availability
for Nova changed from `NOT_AUTHORIZED` to `AUTHORIZED`.

Validated model:

`amazon.nova-2-lite-v1:0`

Application inference model ID:

`us.amazon.nova-2-lite-v1:0`

A direct Bedrock Runtime `converse` call succeeded and returned the expected
response.

This proves that Bedrock generation is currently available for the application.

The earlier handoff section documenting `NOT_AUTHORIZED` and
`ValidationException: Operation not allowed` remains part of the chronological
incident history but no longer describes the current runtime state.

### Real single-turn website E2E validated

After Bedrock authorization was restored, the authenticated local website flow
successfully completed:

Browser
→ Amazon Cognito authentication
→ FastAPI
→ Bedrock Knowledge Base retrieval
→ Nova 2 Lite synthesis
→ citation validation
→ React UI

A real research query returned a synthesized answer with validated arXiv
evidence cards.

### Conversational API contract

The website API now includes first-class conversation models:

- `ConversationMessageRequest`
- `ConversationMessage`
- `ConversationCreateResponse`
- `ConversationResponse`
- `ConversationMessageResponse`

Conversation message requests support:

- `message`
- `max_papers`

The existing website citation model is reused for assistant-message citations.

### Persistent conversation storage

Added:

`src/arxiv_pipeline/api/conversation_store.py`

The implementation uses DynamoDB through `DynamoDBConversationStore`.

Conversation metadata and messages are user-scoped using the authenticated
Cognito `sub`.

The storage layer supports:

- creating a conversation
- adding user and assistant messages
- retrieving conversation messages
- verifying that a conversation belongs to the authenticated user

Conversation IDs and message IDs are generated independently.

### Conversation DynamoDB infrastructure

The state CloudFormation stack now defines:

`arxiv-conversations-dev`

Properties include:

- DynamoDB PAY_PER_REQUEST billing
- partition key: `pk`
- sort key: `sk`
- server-side encryption
- point-in-time recovery

The table was deployed successfully.

Live validation:

- table status: `ACTIVE`
- point-in-time recovery: `ENABLED`

Environment variable used by the API:

`CONVERSATION_TABLE_NAME=arxiv-conversations-dev`

### Contextual retrieval

`PaperRetrievalService.search()` now optionally accepts conversation history.

For conversational retrieval:

- previous user messages are included as retrieval context
- assistant-generated prose is intentionally excluded from retrieval-query
  construction
- the current user message remains part of the query
- existing deterministic query-refinement behavior remains in place

Excluding prior assistant prose reduces the chance that model-generated text
pollutes later retrieval.

### Contextual synthesis

`SynthesisService.synthesize()` and `BedrockGenerationBackend` now optionally
accept conversation history.

When history is present, the generation prompt includes prior conversation
context before the current question.

Existing citation validation remains active.

Backward compatibility for the original single-turn synthesis path is
preserved.

### Conversation REST API

Added authenticated endpoints:

`POST /api/v1/conversations`

Creates a new user-scoped conversation.

`GET /api/v1/conversations/{conversation_id}`

Returns persisted messages for the authenticated user's conversation.

`POST /api/v1/conversations/{conversation_id}/messages`

Runs the full conversational research path:

authenticated user
→ verify conversation ownership
→ load conversation history
→ contextual retrieval
→ persist user message
→ contextual synthesis
→ validate citations
→ persist assistant message
→ return assistant response

A conversation belonging to another user is intentionally indistinguishable
from a nonexistent conversation and returns `404`.

### Frontend multi-turn chat

The React frontend now uses the conversation API instead of treating every
question as an isolated `/api/v1/research` request.

Current behavior:

- creates a conversation on the first question
- stores the conversation ID in `sessionStorage`
- appends the user's message immediately
- sends later questions to the same conversation
- renders assistant responses in sequence
- renders citations for each assistant response
- reuses the same conversation for follow-up questions
- restores persisted conversation history after browser refresh
- clears local conversation state on logout

### Frontend validation

Frontend automated validation after the conversation work:

- Vitest: 4 tests passed
- production TypeScript/Vite build: passed
- oxlint: 0 warnings, 0 errors

Covered behavior includes:

- base application render
- first conversation creation
- follow-up reuse of the same conversation
- conversation restoration after refresh

### Backend validation

Focused backend validation for the conversational milestones passed:

- 88 relevant tests passed
- Ruff passed
- CloudFormation lint passed
- `git diff --check` passed

A new full-suite run should still be completed before the deployment
checkpoint is committed and promoted.

### Real local multi-turn E2E validated

A real authenticated browser session successfully completed the new
conversational flow.

First question:

`What approaches improve transformer attention efficiency?`

The system returned a synthesized answer grounded in retrieved arXiv evidence.

Follow-up question:

`Which of these works best for long-context inference?`

The second answer correctly remained within the earlier transformer-attention
context and retrieved additional evidence specifically relevant to
long-context inference.

The follow-up response contained its own validated arXiv citations.

The browser was then refreshed and the previously persisted conversation was
restored successfully.

Validated runtime path:

Browser
→ Cognito
→ FastAPI
→ DynamoDB conversation store
→ contextual Knowledge Base retrieval
→ Nova 2 Lite contextual synthesis
→ citation validation
→ DynamoDB assistant-message persistence
→ React conversation rendering
→ refresh restoration

This completes the local persistent multi-turn research-chat milestone.

### Eight-step delivery roadmap status

Completed:

1. conversational API contract
2. DynamoDB conversation persistence
3. contextual retrieval and synthesis
4. conversation API endpoints
5. multi-turn React frontend
6. real local multi-turn E2E

Remaining:

7. deploy backend and frontend
8. final deployed validation, documentation, and private-beta URL

### Current deployment state

The multi-turn application works locally but the final website deployment path
has not yet been created.

The repository still needs the production/private-beta website infrastructure,
including:

- API ECS/Fargate service
- API task/execution IAM
- Application Load Balancer
- API production environment variables
- frontend S3 hosting origin
- CloudFront distribution
- production Cognito callback/logout URLs
- production frontend-to-API routing

The old manually maintained ECS API task-definition file is not the deployment
source of truth for this new application path.

### Scope preserved

No full arXiv backfill was started.

`tmp/` remains local/untracked and must not be staged.

The existing ingestion pipeline and MCP path remain unchanged.

### Next milestone

Step 7 of 8 — deploy the private-beta application.

Before creating infrastructure:

1. inspect the current default VPC and subnets
2. inspect whether an API ECR repository already exists
3. define the dedicated API deployment CloudFormation stack
4. run the full backend/frontend validation suite
5. commit and push the multi-turn checkpoint
6. deploy the API image and ECS/Fargate service
7. deploy the frontend through S3/CloudFront
8. update Cognito production callback/logout URLs
9. validate the deployed authenticated research flow

Step 8 will perform final deployed E2E validation and produce the shareable
private-beta URL.

---

## Multi-turn conversation hardening after extended browser regression — 2026-10-05

### Regression discovered

A longer real browser conversation exposed two multi-turn issues after the
initial Step 6 validation.

The third follow-up initially failed with:

`CitationValidationError: quantitative claim contains no citation`

The conversation API did not catch that error, so it escaped as an HTTP 500.

After adding controlled error handling, a later retry exposed a second issue:

`CitationValidationError: unsupported citation: 2606.05208`

The unsupported citation came from prior assistant conversation history rather
than from the papers retrieved for the current turn.

### Citation-validation recovery

Strict citation validation remains enabled.

The system now performs one citation-repair retry when synthesis output fails
citation validation.

The retry uses stronger generation instructions requiring:

- every quantitative statement to include an exact current `[paper_id]`
  citation in the same sentence
- factual conclusions and comparisons to be supported by current evidence
- unsupported numbers to be omitted
- citations to use only IDs present in the current retrieved evidence

If the retry still fails validation, the conversation endpoint returns a
controlled:

`503 RESEARCH_UNAVAILABLE`

instead of leaking an uncaught exception or raw traceback.

### Conversation API error handling

The conversation message endpoint now mirrors the existing research endpoint
error contract for synthesis failures.

Handled failures include:

- `SynthesisUnavailableError`
- `CitationValidationError`

Responses include:

- stable `ErrorResponse`
- `X-Request-ID`
- `Cache-Control: no-store`

Unexpected synthesis errors return a controlled internal-error response.

Minimal internal logging was added so synthesis failures can be diagnosed
without exposing sensitive exception details to the client.

### Assistant-history citation contamination fix

Prior assistant messages are no longer passed into retrieval or synthesis
context.

The system now uses prior user messages only for conversational context.

Reason:

assistant-generated responses may contain citations that were valid for an
earlier turn but are not part of the current turn's retrieved evidence.

Allowing those previous assistant citations into the next prompt caused Nova
to reuse old paper IDs, which correctly failed the current citation validator.

Current conversational grounding model:

persisted conversation
→ recent history
→ user messages only
→ current-turn retrieval
→ current-turn evidence
→ Nova synthesis
→ current-turn citation validation

This preserves conversational intent while preventing earlier generated text
from becoming evidence.

### Recent-history window fix

The conversation store previously queried DynamoDB with:

`ScanIndexForward=True`

combined with:

`Limit=20`

That selected the oldest 20 messages in a long conversation.

The store now queries with:

`ScanIndexForward=False`

to select the newest messages, then reverses the returned items in Python
before returning them to the caller.

Current behavior:

DynamoDB newest-first query
→ select newest 20 messages
→ reverse
→ chronological order for retrieval/synthesis

This provides a rolling recent-context window instead of freezing context on
the earliest turns of a long conversation.

### Extended real browser regression validation

A fresh authenticated conversation successfully completed seven consecutive
research questions in the same chat:

1. transformer attention efficiency approaches
2. best approach for long-context inference
3. short-context inference
4. sparse attention vs KV-cache compression trade-offs
5. compute-focused optimization
6. memory-constrained deployment recommendation
7. summary of the discussion

The originally failing third question succeeded after the fixes.

Later follow-ups remained contextually coherent and returned validated
current-turn arXiv citations.

### Validation after hardening

Full backend suite:

- 147 tests passed
- 5 existing dependency deprecation warnings

Static and infrastructure validation:

- Ruff passed
- CloudFormation lint passed
- `git diff --check` passed

Frontend:

- 4 Vitest tests passed
- production Vite build passed
- oxlint: 0 warnings, 0 errors

### Step 6 status

Step 6 of 8 is complete.

Validated behavior now includes:

- authenticated multi-turn research
- persistent DynamoDB conversation history
- browser refresh restoration
- current-turn retrieval grounding
- current-turn citation validation
- one citation-repair retry
- controlled synthesis failure handling
- user-only conversational context
- rolling most-recent-20-message context window
- seven consecutive real browser turns

### Next milestone

Step 7 of 8 — deploy the private-beta application.

Next actions:

1. inspect default VPC and subnets
2. inspect API ECR repository state
3. define the API ECS/Fargate + ALB deployment stack
4. build and push the API image
5. deploy the backend
6. deploy frontend S3/CloudFront
7. configure production Cognito callback/logout URLs
8. validate the deployed authenticated multi-turn research flow


---

## Step 7 backend deployment checkpoint - 2026-10-08

### Status

Step 7 deployment is in progress.

The backend infrastructure is now deployed and serving successfully on AWS.

### Backend CloudFormation stack

Stack:

`arxiv-website-api-dev`

The stack currently manages the dedicated website backend resources including:

- ECR repository
- ECS/Fargate cluster and service
- task definition
- execution role
- application task role
- CloudWatch log group
- internet-facing Application Load Balancer
- target group
- listener
- ALB and task security groups

The service was initially bootstrapped with `DesiredCount=0` so that the
ECR repository could exist before the first application image was pushed.

After publishing and verifying the application image, the stack was updated
to `DesiredCount=1`.

### Backend container image

Repository:

`559050237716.dkr.ecr.us-east-1.amazonaws.com/arxiv-website-api-dev`

The first Docker push exposed a BuildKit provenance/attestation issue.

The original Git-SHA tag resolved to a small metadata artifact instead of the
intended deployable application image.

The application was rebuilt explicitly for the Fargate runtime with:

- platform: `linux/amd64`
- BuildKit provenance disabled

Correct deployed image tag:

`1245c2e99b9e68009be4e8ffbf26354862aa04cd-amd64`

Verified image digest:

`sha256:9de5440d72592251bb49e0ef94a3ed0bb7e313754f33b6e89a43f36c53961eb8`

Verified ECR image properties:

- status: ACTIVE
- size: 93,266,681 bytes
- manifest: `application/vnd.docker.distribution.manifest.v2+json`

The ECR repository uses immutable tags, so the failed artifact tag was not
silently overwritten.

### ECS/Fargate runtime verification

ECS service:

`arxiv-website-api-service-dev`

Cluster:

`arxiv-website-api-cluster-dev`

Verified state:

- desired tasks: 1
- running tasks: 1
- pending tasks: 0
- failed tasks: 0
- deployment status: PRIMARY
- service reached steady state

### Load balancer verification

ALB DNS name:

`arxiv-web-api-dev-1806240518.us-east-1.elb.amazonaws.com`

Target group:

`arn:aws:elasticloadbalancing:us-east-1:559050237716:targetgroup/arxiv-web-api-dev/9eb02993f21afbf9`

Verified target:

- target IP: `172.31.83.251`
- target port: `8080`
- target health: `healthy`

External health request:

`GET /health`

returned:

`HTTP/1.1 200 OK`

with:

`{"status":"healthy","service":"arxiv-research-paper-assistant"}`

This verifies the path:

Internet
→ ALB
→ target group
→ ECS/Fargate task
→ Uvicorn
→ FastAPI

### Authentication smoke-test status

An unauthenticated:

`POST /api/v1/conversations`

correctly returned:

`401 Unauthorized`

The first authenticated test also returned 401.

Local JWT inspection showed that the copied Cognito access token had expired.
The token otherwise contained the expected:

- Cognito user-pool issuer
- application client ID
- `token_use=access`

A fresh Cognito access token was obtained and locally verified with:

`expired: False`

The deployed authenticated conversation flow has not yet been re-tested with
the fresh token.

### Exact next step

Use the fresh Cognito access token against the deployed backend:

1. `POST /api/v1/conversations`
2. verify conversation creation and DynamoDB access
3. `POST /api/v1/conversations/{conversation_id}/messages`
4. verify Bedrock Knowledge Base retrieval
5. verify Nova synthesis and citation validation
6. fetch the conversation to verify persistence

After the deployed backend application path is validated, continue Step 7 with
the S3 + CloudFront frontend deployment and deployed browser E2E validation.

### Step 7 status

Step 7 of 8 is IN PROGRESS.

---

## Step 7 deployed backend application validation - 2026-10-08

### Authenticated deployed smoke test

A fresh Cognito access token was verified as non-expired.

Authenticated conversation creation against the deployed ALB succeeded:

`POST /api/v1/conversations`

Result:

- HTTP 200
- conversation ID:
  `8f11c0cf-7a67-44a9-aade-f1c1e47bad5a`

This verified deployed:

- Cognito JWT validation
- user identity extraction
- Fargate outbound access to Cognito JWKS
- ECS task-role access to DynamoDB
- conversation metadata persistence

### Deployed RAG validation

The following question was sent through the deployed conversation endpoint:

`What are the main efficiency benefits of attention mechanisms?`

Endpoint:

`POST /api/v1/conversations/{conversation_id}/messages`

Result:

- HTTP 200
- Bedrock Knowledge Base retrieval succeeded
- Nova synthesis succeeded
- citation validation succeeded
- response contained grounded arXiv citations
- user and assistant messages were persisted

The deployed request path was therefore validated as:

Cognito authentication
→ ALB
→ ECS/Fargate FastAPI
→ DynamoDB conversation lookup
→ Bedrock Knowledge Base retrieval
→ Nova synthesis
→ citation validation
→ DynamoDB persistence
→ HTTP 200 response

### Conversation restoration validation

`GET /api/v1/conversations/{conversation_id}`

returned HTTP 200 and restored both:

- the original user message
- the generated assistant response with citations

This validates the deployed backend flow:

create
→ retrieve
→ synthesize
→ cite
→ persist
→ restore

### Backend deployment status

The core deployed backend application path is now validated end-to-end.

Step 7 is still IN PROGRESS because the production-style frontend deployment
through S3 + CloudFront and the final deployed browser E2E remain outstanding.


---

## Step 7 deployment complete - 2026-10-09

### Status

Step 7 of 8 is complete.

The backend and frontend are now deployed to AWS and the full browser-based
multi-turn research flow has been validated.

### Frontend infrastructure

CloudFormation stack:

`arxiv-website-frontend-dev`

Frontend bucket:

`arxiv-website-frontend-dev-559050237716`

CloudFront distribution:

`ELEFSJOF6CYU9`

CloudFront domain:

`dv6962rxaits8.cloudfront.net`

Website URL:

`https://dv6962rxaits8.cloudfront.net`

Architecture:

Browser
→ CloudFront HTTPS
→ private S3 for frontend assets

and:

Browser `/api/*`
→ CloudFront
→ ALB
→ ECS/Fargate FastAPI

The S3 bucket remains private and is accessed by CloudFront through Origin
Access Control.

### Frontend deployment fixes

Two CloudFront/S3 deployment issues were diagnosed and corrected.

1. The initial CloudFront deployment used an invalid managed cache-policy ID
   for the `/api/*` behavior.

   The API behavior now uses the correct AWS managed `CachingDisabled` policy:

   `4135ea2d-6df8-44a3-9df3-4b5a84be39ad`

2. The first live S3 request returned `AccessDenied`.

   Inspection showed that the bucket-policy `AWS:SourceArn` contained an
   unintended trailing newline caused by a multiline YAML scalar.

   The policy was changed to an inline `!Sub` string so that the CloudFront
   distribution ARN exactly matches the signed request source ARN.

After the fix:

`GET https://dv6962rxaits8.cloudfront.net`

returned:

`HTTP/2 200`

### Cognito deployed URLs

The existing localhost development URLs were preserved.

Callback URLs now include:

- `http://localhost:5173/auth/callback`
- `https://dv6962rxaits8.cloudfront.net/auth/callback`

Logout URLs now include:

- `http://localhost:5173/`
- `https://dv6962rxaits8.cloudfront.net/`

The OAuth authorization-code + PKCE flow continues to use the dedicated
website Cognito app client.

### Production frontend build

The production Vite build used the CloudFront callback and logout URLs.

The production bundle was verified not to contain the localhost redirect URI.

The compiled frontend artifacts were uploaded to the private S3 bucket and
served through CloudFront.

### Deployed browser E2E

The deployed website successfully completed:

1. Cognito authentication
2. initial research question
3. Bedrock Knowledge Base retrieval
4. Nova synthesis
5. citation rendering
6. follow-up research question using conversation context
7. additional multi-turn follow-up
8. persisted conversation restoration after browser refresh

The deployed application path is therefore validated as:

CloudFront frontend
→ Cognito
→ CloudFront `/api/*`
→ ALB
→ ECS/Fargate
→ DynamoDB
→ Bedrock Knowledge Base
→ Nova
→ citation validation
→ persisted multi-turn conversation

### Remaining work

Step 8 is the final deployed validation and project closeout:

- run the complete automated validation suite
- inspect final Git state
- commit and push the deployment work
- review remaining public-beta hardening items
- document the final shareable URL and deployment state

### Step 7 status

Step 7 of 8 is complete.

---

## Step 8 final hardening complete - 2026-10-09

### Status

Step 8 public-beta hardening is complete.

The deployed website API now has:

- per-user DynamoDB rate limiting on the multi-turn conversation message endpoint
- CloudFront-only origin access to the public ALB
- immutable commit-SHA-tagged backend deployment
- healthy ECS Fargate service after redeployment

### Conversation message rate limiting

The endpoint:

`POST /api/v1/conversations/{conversation_id}/messages`

now applies the same per-user DynamoDB-backed rate limiter used by the research path.

Placement:

authentication
→ conversation ownership check
→ rate-limit check
→ history loading
→ Bedrock retrieval
→ Nova synthesis
→ persistence

This preserves authentication and ownership semantics while preventing excess requests from reaching the expensive retrieval and generation path.

Behavior covered by tests:

- allowed users continue through the normal RAG path
- exceeded limit returns HTTP 429
- limiter failure returns controlled HTTP 500
- blocked requests do not proceed to history loading, retrieval, or synthesis

Live deployed validation confirmed:

- requests 1 through 10 returned HTTP 200
- request 11 returned HTTP 429
- error code was `RATE_LIMIT_EXCEEDED`

### Direct ALB bypass hardening

Previously the API ALB security group allowed:

`0.0.0.0/0` on TCP port 80

even though CloudFront was the intended public entry point.

The ALB security group now accepts port 80 only from the AWS-managed CloudFront origin-facing prefix list.

Current dev prefix list:

`pl-3b927c52`

Name:

`com.amazonaws.global.cloudfront.origin-facing`

The CloudFormation template accepts the prefix-list ID through:

`CloudFrontOriginFacingPrefixListId`

and configures:

`SourcePrefixListId`

instead of public CIDR ingress.

The ECS task security group remains unchanged and continues to accept port 8080 only from the ALB security group.

Effective deployed network path:

Internet
→ CloudFront
→ ALB restricted to CloudFront origin-facing ranges
→ ECS task restricted to ALB security group

### Live network validation

CloudFront API path:

`https://dv6962rxaits8.cloudfront.net/api/v1/conversations`

returned HTTP 405 for an intentional GET request.

This is expected because that route supports POST, and confirms that:

CloudFront
→ ALB
→ FastAPI

remains reachable after the security-group restriction.

Direct ALB access:

`http://arxiv-web-api-dev-1806240518.us-east-1.elb.amazonaws.com/health`

timed out after the ALB ingress restriction.

This confirms direct internet-to-ALB access is blocked.

### Final backend artifact

Hardening source commit:

`972889ec55edf1c5387a88a43aab95757863e7f2`

Backend image tag:

`972889ec55edf1c5387a88a43aab95757863e7f2-amd64`

The image was built for:

- OS: linux
- architecture: amd64

The final ECS deployment uses:

`arxiv-website-api-dev:4`

Final ECS state:

- Desired: 1
- Running: 1
- Pending: 0
- Failed: 0

### Final validation

Before final deployment:

- `pytest -q` → 166 passed, 5 known SWIG/PyMuPDF deprecation warnings
- `ruff check src tests` → passed
- CloudFormation lint for website API and frontend templates → passed
- `git diff --check` → passed

### Step 8 result

The private-beta website deployment is now hardened against the two identified public-entry risks:

1. unbounded multi-turn Bedrock usage through the conversation endpoint
2. direct public bypass of CloudFront through the ALB

Step 8 of 8 is complete.

---

## Website deep-hibernation + restart runbook - 2026-11-05

### Purpose

The standalone website is being intentionally taken offline to stop recurring AWS runtime costs while preserving the durable project state required to resume later.

This is a cost-control pause, not a project reset.

Source-of-truth for restart:

- GitHub repository: `131219/arxiv-bedrock-kb-pipeline`
- branch/checkpoint used for the completed website milestone: `feature/website-api-contract`
- handoff: `docs/project-handoff.md`
- website API IaC: `infrastructure/cloudformation/templates/website-api.yaml`
- website frontend IaC: `infrastructure/cloudformation/templates/website-frontend.yaml`
- persistent state IaC: `infrastructure/cloudformation/templates/state.yaml`
- backend container source: repository code + `Dockerfile.api`

Do not redesign the application when resuming. Redeploy the existing architecture unless there is a deliberate new engineering decision.

### Hibernation checkpoint

Completed before this handoff update:

1. ECS service `arxiv-website-api-service-dev` was scaled to:
   - desired: 0
2. Frontend S3 deployment bucket `arxiv-website-frontend-dev-559050237716` was emptied.
3. CloudFormation stack `arxiv-website-frontend-dev` was deleted successfully.
4. Images in ECR repository `arxiv-website-api-dev` were deleted successfully.

The previously deployed CloudFront distribution/domain is no longer a restart target. A future frontend deployment may create a new distribution/domain.

Still to complete/verify after this checkpoint:

1. delete CloudFormation stack `arxiv-website-api-dev`
2. verify the ALB, ECS service/cluster resources created by that stack, security groups, ECR repository, and API log group are gone
3. delete Bedrock Managed Knowledge Base `L5V7IRHDAG` if the goal remains minimum ongoing cost
4. verify remaining recurring AWS charges after Cost Explorer catches up

Do not mark these pending items complete until AWS confirms deletion.

### Resources intentionally preserved for restart

Preserve unless explicitly deciding to destroy project state:

- GitHub repository and full commit history
- `docs/project-handoff.md`
- processed corpus bucket `arxiv-bedrock-kb-prateek-559050237716`
- DynamoDB state/conversation tables
- dedicated website Cognito user pool and users
- AWS Budget alert
- ingestion infrastructure/source needed to regenerate or re-ingest the corpus

Current dedicated website Cognito configuration from the completed deployment:

- user pool: `us-east-1_Eu8jubWKO`
- app client: `1vdrv1t7i7edngng9j903vj5r6`
- Cognito domain: `arxiv-website-dev-559050237716.auth.us-east-1.amazoncognito.com`

Cognito remains the identity source. Do not move user passwords into DynamoDB or application storage.

### Important restart consequence of deleting the Managed Knowledge Base

The old Knowledge Base ID:

`L5V7IRHDAG`

and old data source ID:

`YX4U92DHGS`

must be treated as historical identifiers if the Knowledge Base is deleted.

On restart:

1. recreate a Managed Bedrock Knowledge Base for the preserved processed corpus
2. recreate/connect its data source
3. run ingestion against the preserved S3 corpus
4. wait for ingestion to complete successfully
5. record the NEW Knowledge Base ID and data source ID
6. pass the new Knowledge Base ID into the website API deployment
7. update this handoff with the new identifiers

Never hard-code or assume the deleted Knowledge Base ID still exists.

### Website restart procedure

Use this order when the website needs to go live again.

#### 1. Restore AWS CLI access

Authenticate:

`aws sso login --profile arxiv-pipeline --use-device-code`

Verify:

`aws sts get-caller-identity --profile arxiv-pipeline`

Expected AWS account:

`559050237716`

Region:

`us-east-1`

#### 2. Restore repository checkpoint

Use the repository state described by this handoff.

Before deploying:

- fetch/pull the intended branch
- inspect `git status`
- do not stage or modify `tmp/`
- run the existing test/lint/CloudFormation validation suite
- use feature-branch → PR/CI → merge workflow for new engineering changes

The website was fully validated before hibernation with:

- 166 pytest tests passing
- Ruff passing
- website CloudFormation lint passing
- browser authentication
- multi-turn RAG
- citation validation
- persistence
- rate limiting
- CloudFront-only ALB ingress

#### 3. Verify persistent state before recreating runtime

Confirm that the intentionally preserved resources still exist:

- processed S3 corpus
- DynamoDB conversation/state tables
- dedicated Cognito user pool/client

If any were intentionally deleted later, restore/recreate them before continuing.

#### 4. Recreate the Bedrock Knowledge Base if it was deleted

Use the preserved processed corpus as the source.

The application expects:

- a Managed Bedrock Knowledge Base
- fresh semantic retrieval from that Knowledge Base
- Nova synthesis model `us.amazon.nova-2-lite-v1:0`

After recreation and ingestion, verify retrieval independently before deploying the website API.

Record the new Knowledge Base ID and use it for the API stack parameter `KnowledgeBaseId`.

#### 5. Recreate backend infrastructure

Deploy:

`infrastructure/cloudformation/templates/website-api.yaml`

Stack name:

`arxiv-website-api-dev`

Important parameters/configuration include:

- Environment = `dev`
- ProjectName = `arxiv`
- VPC and public subnet IDs for the chosen deployment VPC
- current Knowledge Base ID
- synthesis model = `us.amazon.nova-2-lite-v1:0`
- Cognito user pool ID = `us-east-1_Eu8jubWKO`
- Cognito app client ID = `1vdrv1t7i7edngng9j903vj5r6`
- AWS-managed CloudFront origin-facing prefix-list ID for the current region
- immutable backend image tag
- DesiredCount = 1 only after a valid backend image exists in ECR

The stack recreates the API runtime architecture:

CloudFront origin
→ ALB
→ ECS/Fargate FastAPI

The ALB ingress must remain restricted to the AWS-managed CloudFront origin-facing prefix list. Do not reopen it to `0.0.0.0/0`.

#### 6. Rebuild and push backend image

Rebuild from the repository for:

- OS: linux
- architecture: amd64
- provenance disabled, matching the previously validated Fargate-compatible build approach

Use an immutable commit-SHA-based tag.

Push to the ECR repository created by the API stack.

Update/redeploy the API stack/service to the immutable image tag and set DesiredCount to 1.

Wait for:

- desired = 1
- running = 1
- pending = 0
- healthy target in the ALB target group

Verify `/health` through the intended path.

#### 7. Recreate frontend infrastructure

Deploy:

`infrastructure/cloudformation/templates/website-frontend.yaml`

Stack name:

`arxiv-website-frontend-dev`

Pass the recreated API ALB DNS name as the API origin.

This stack recreates:

- private S3 frontend bucket
- CloudFront Origin Access Control
- CloudFront distribution
- `/api/*` routing to the ALB

Capture the NEW CloudFront distribution ID and domain. Do not assume the old domain `dv6962rxaits8.cloudfront.net` will return.

#### 8. Update Cognito redirect/logout URLs

After the new CloudFront domain is known, ensure the dedicated Cognito website app client includes:

Callback URL:

`https://<new-cloudfront-domain>/auth/callback`

Logout URL:

`https://<new-cloudfront-domain>/`

Keep localhost development URLs only if local development still needs them.

The browser login flow remains:

Cognito Managed Login
→ Authorization Code + PKCE
→ callback
→ access token
→ browser `sessionStorage`
→ Bearer token to FastAPI

The current frontend does not implement automatic refresh-token persistence. Do not claim otherwise without implementing and validating it.

#### 9. Build and upload the production frontend

Build the React/Vite frontend using the NEW deployed Cognito callback/logout URLs.

Verify the production bundle does not accidentally contain an obsolete CloudFront callback or localhost-only production configuration.

Upload the compiled frontend artifacts to the recreated private frontend S3 bucket.

Invalidate CloudFront if necessary after deployment.

#### 10. Re-run deployed E2E validation

Do not call the website restored until all of these pass:

1. CloudFront root returns the frontend
2. Cognito signup/login for a valid user works
3. authentication callback succeeds
4. `POST /api/v1/conversations` succeeds
5. first research question performs fresh Bedrock KB retrieval
6. Nova synthesis succeeds
7. citations pass validation and render
8. follow-up question uses prior USER turns as conversational context
9. previous ASSISTANT output is not treated as retrieval evidence
10. user + assistant messages persist to DynamoDB
11. conversation restoration works
12. rate limiter allows 10 requests per 60 seconds per authenticated user and blocks the 11th with HTTP 429
13. direct ALB internet access remains blocked
14. CloudFront `/api/*` continues to reach the backend

### Cost-control rule after restart

The main recurring website costs observed before hibernation were:

- Application Load Balancer
- VPC/public networking
- ECS/Fargate
- Bedrock Managed Knowledge Base

Cognito, DynamoDB, and S3 were negligible at the observed development traffic level.

If the website is not actively needed for a material period, use this hibernation runbook again instead of leaving the always-on stack running.

Keep the AWS Budget alert enabled.

### Resume summary for a fresh chat/engineer

If resuming from hibernation, do NOT restart development from scratch.

Read this handoff first, then:

preserved GitHub + corpus + DynamoDB + Cognito
→ recreate/re-ingest Managed Bedrock Knowledge Base if deleted
→ deploy backend CloudFormation
→ build/push immutable amd64 backend image
→ run ECS service
→ deploy frontend CloudFormation
→ update Cognito URLs to the new CloudFront domain
→ build/upload frontend
→ execute full deployed E2E validation

The website's original 8-step implementation milestone was complete before hibernation. The task on resume is infrastructure restoration and validation, not reimplementation.

### Hibernation final state

As of 2026-11-05, the standalone website is intentionally offline.

Confirmed absent:

- website ECS service/runtime
- Application Load Balancer
- CloudFront distribution
- Elastic IP addresses
- NAT Gateways
- Managed Bedrock Knowledge Base

Intentionally preserved:

- GitHub repository and handoff
- processed arXiv corpus in S3
- DynamoDB state/conversation tables
- dedicated website Cognito user pool/client/users
- AWS Budget alert
- reusable Infrastructure as Code and application source

Expected cost posture:

- the former recurring ALB + VPC/public IPv4 + ECS/Fargate + Managed Knowledge Base charges should stop
- only very small storage/state charges may remain for preserved S3/DynamoDB or other retained resources
- Cost Explorer may lag, so verify the post-hibernation run rate after billing data updates

Restart rule:

Do not try to revive deleted historical resource IDs. Follow the restart runbook in this handoff, recreate the Managed Knowledge Base and website infrastructure, record newly created IDs/domains, then rerun the full deployed E2E validation.

---

## Final deep-hibernation verification — 2026-11-24

This section supersedes the resource-status portion of the 2026-11-05 hibernation checkpoint. The earlier architecture history and restart runbook remain valid.

### Additional cleanup completed

The remaining AWS runtime/support resources were removed:

- legacy ECS API service and cluster
- AWS Batch job queue `arxiv-job-queue-dev`
- AWS Batch Fargate compute environment `arxiv-fargate-compute-dev`
- Batch-created ECS cluster
- ECR repositories `arxiv-pipeline-dev`, `arxiv-mcp-dev`, `arxiv-pipeline`, and `arxiv-api`, including their images
- 9 remaining CloudWatch alarms
- CloudWatch dashboard `arxiv-pipeline-dev`
- 10 remaining CloudWatch log groups

Final CLI verification returned:

```text
ECS clusters: []
AWS Batch compute environments: []
AWS Batch job queues: []
ECR repositories: []
CloudWatch alarms: []
CloudWatch dashboards: []
CloudWatch log groups: []
```

No ECS/Fargate or Batch compute is running.

### Durable state intentionally preserved

S3 corpus bucket:

`arxiv-bedrock-kb-prateek-559050237716`

Latest inspection:

```text
11,470 objects
387.8 MiB
```

Preserved DynamoDB tables:

- `arxiv-archive-processing-dev`
- `arxiv-conversations-dev`
- `arxiv-research-rate-limit-dev`

Preserved Cognito user pools:

- `us-east-1_7iSH7E7pu` — `arxiv-mcp-dev-users`
- `us-east-1_Eu8jubWKO` — `arxiv-website-dev-users`

These resources are intentionally retained to make restoration faster.

### Billing verification

Cost Explorer for 2026-11-24 returned no charged services:

```text
Services: []
```

Billing data can lag, so Cost Explorer should still be checked after future restores or shutdowns.

### Restore rule

Do not rebuild the application from scratch.

Use the existing restart runbook in this handoff:

```text
GitHub source
+ preserved S3 corpus
+ preserved DynamoDB state
+ preserved Cognito identity
→ recreate Bedrock Knowledge Base
→ recreate ECR/images
→ redeploy ECS/Fargate + ALB
→ redeploy CloudFront frontend
→ update Cognito callback/logout URLs
→ run full E2E validation
```

Historical Bedrock Knowledge Base ID `L5V7IRHDAG`, data source ID `YX4U92DHGS`, and CloudFront domain `dv6962rxaits8.cloudfront.net` are deleted historical identifiers and must not be treated as live resources.


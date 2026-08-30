# Project Instructions

This repository is the arXiv → AWS Bedrock Knowledge Base → MCP
research assistant project.

## Source of truth

Before making any code or infrastructure changes:

1. Read `docs/project-handoff.md`.
2. Treat `docs/project-handoff.md` as the current source of truth for:
   - architecture
   - AWS resources
   - completed milestones
   - current branch/workflow
   - known issues
   - next unfinished work
3. If older docs, comments, or code appear to conflict with the handoff,
   do not silently choose one. Inspect the implementation and ask before
   making an architectural change.

## Current architecture

User / MCP client
→ Cognito OAuth/JWT
→ Amazon Bedrock AgentCore Runtime
→ MCP server
→ `search_papers`
→ Amazon Bedrock Knowledge Base
→ processed arXiv corpus in S3

For the current ChatGPT product path:
- ChatGPT performs reasoning and final research synthesis.
- Do not add a second generation LLM unless explicitly required by the
  product architecture.

## Development workflow

Use:

feature branch
→ local tests
→ lint
→ push
→ PR
→ CI
→ merge
→ environment promotion

Do not use `main` as the everyday development branch.

## Engineering rules

- Prefer small, testable changes.
- Diagnose from logs and evidence before changing code or AWS infrastructure.
- Do not create unnecessary AWS services.
- Be cost-conscious.
- Do not start a full arXiv backfill unless explicitly requested.
- Preserve existing working infrastructure unless a change is necessary.
- Add or update tests with behavior changes.
- Run relevant pytest tests after Python changes.
- Run Ruff on modified Python files.
- Run the full test suite before meaningful commits when practical.
- Do not weaken authentication or IAM permissions for convenience.

## MCP/product rules

Current MCP tool:
- `search_papers`

Important behavior already implemented:
- Bedrock KB performs semantic retrieval.
- MCP retrieves extra candidate chunks.
- Results are deduplicated by `paper_id`.
- `top_k` represents unique papers where enough candidates exist.
- Public `arxiv_url` is returned for each paper.
- Search uses all papers currently indexed in the KB.
- ChatGPT can already perform multi-paper synthesis using retrieved evidence.

Do not rebuild functionality that is already working unless testing shows
a real problem.

## AWS deployment

The MCP server is containerized and hosted on AgentCore Runtime.

For AgentCore MCP images:
- use the dedicated MCP Dockerfile
- build for ARM64
- disable provenance when pushing to ECR if required by the current setup
- use immutable Git SHA image tags
- verify the ECR image before updating AgentCore
- preserve Cognito/JWT/network/environment configuration during runtime updates

Always confirm exact current resource IDs and deployment state from
`docs/project-handoff.md` before running AWS mutation commands.

## Documentation

After a meaningful milestone:
1. update `docs/project-handoff.md`
2. run validation
3. commit the handoff update

Do not update the handoff for every trivial edit.

## Working style

When starting a new task:
1. explain what you found
2. identify the smallest required next step
3. avoid unnecessary scope expansion
4. do not change code until the requested task is understood

For detailed current project state, always read:

`docs/project-handoff.md`

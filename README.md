<div align="center">

# Hybrid RAG Internal Docs

### Production-style retrieval with hybrid search and verified citations

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

</div>

---

## Overview

Indexes internal documentation, combines hashed dense retrieval with BM25 using Reciprocal Rank Fusion, reranks evidence, and returns grounded answers with source references and confidence scores.

## Core capabilities

| Capability | Implementation |
|---|---|
| Multi-format ingestion | Text and Markdown are native; other loaders can be added through the same interface. |
| Three chunking strategies | Fixed, structure-aware recursive, and semantic boundary chunking. |
| Hybrid retrieval | Dense similarity, BM25, RRF fusion, and lexical reranking. |
| Grounded answers | Inline citations, support checks, low-confidence refusal. |
| Evaluation | Seed corpus and repeatable Q&A evaluation script. |
| Interfaces | FastAPI, CLI, Streamlit, Docker, and CI. |

## Architecture

```mermaid
flowchart LR
D[Documents] --> C[Chunking]
C --> V[Dense index]
C --> B[BM25 index]
Q[Question] --> V
Q --> B
V --> F[RRF fusion]
B --> F
F --> R[Reranker]
R --> G[Grounded answer]
G --> X[Citation verification]
```

## Quick start on Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard]"
Copy-Item .env.example .env
pytest -q
hybrid-rag seed
hybrid-rag serve
```

API documentation: `http://localhost:8606/docs`

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## Repository layout

```text
src/        application and domain logic
tests/      automated tests
data/       safe sample inputs and seed data
dashboard/  Streamlit review and analytics UI
scripts/    seed, evaluation, and demo commands
docs/       architecture notes
```

## Configuration and safety

- The default mode is offline and uses deterministic demo adapters.
- Cloud providers are optional and require keys placed only in `.env` or repository secrets.
- Sample data is synthetic. Do not upload private production logs or documents.
- Run `pytest -q` before every push.

### Useful commands

```powershell
hybrid-rag seed
hybrid-rag ask "How long do refunds take?"
streamlit run dashboard/app.py
```

## GitHub

See [GITHUB_SETUP.md](GITHUB_SETUP.md) for the exact push commands and [DAILY_COMMIT_PLAN.md](DAILY_COMMIT_PLAN.md) for genuine follow-up improvements.

## License

[MIT](LICENSE)

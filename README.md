<div align="center">

# 🔎 Hybrid RAG for Internal Documentation

### Dense Retrieval, BM25, Reranking, Citations, and Confidence-Aware Answers

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Service-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![RAG](https://img.shields.io/badge/Retrieval-Hybrid-6C63FF?style=for-the-badge)](https://en.wikipedia.org/wiki/Retrieval-augmented_generation)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-F7DF1E?style=for-the-badge)](LICENSE)

**A retrieval system that combines lexical and semantic search to produce grounded answers with source-level citations.**

</div>

---

## Overview

This project implements a hybrid Retrieval-Augmented Generation pipeline for internal documentation.

Documents are parsed, chunked, indexed, and retrieved through both dense semantic search and BM25 keyword search. Results are merged using Reciprocal Rank Fusion, reranked, and used to construct an answer with inline citations.

The system estimates retrieval and citation confidence and refuses to answer when the available evidence is insufficient.

## Architecture

```mermaid
flowchart LR
    D[Documents] --> P[Parser]
    P --> C[Chunking Pipeline]
    C --> V[Dense Vector Index]
    C --> B[BM25 Index]

    Q[User Question] --> DS[Dense Search]
    Q --> KS[Keyword Search]

    V --> DS
    B --> KS

    DS --> RRF[Reciprocal Rank Fusion]
    KS --> RRF
    RRF --> RR[Reranker]
    RR --> G[Grounded Answer Generator]
    G --> CV[Citation Validation]
    CV --> CF[Confidence Gate]
    CF -->|Supported| A[Answer with Citations]
    CF -->|Insufficient Evidence| X[Refusal]
```

## Core Capabilities

| Capability | Description |
|---|---|
| Multi-format ingestion | Supports text, Markdown, HTML, and PDF sources |
| Flexible chunking | Includes fixed, recursive, and semantic chunking strategies |
| Dense retrieval | Finds semantically related passages |
| BM25 retrieval | Preserves exact-term and keyword relevance |
| Rank fusion | Combines independent retrievers using Reciprocal Rank Fusion |
| Reranking | Reorders candidates using final relevance signals |
| Duplicate control | Removes repeated or near-identical retrieved content |
| Grounded generation | Restricts answer generation to retrieved evidence |
| Inline citations | Associates claims with source passages |
| Citation validation | Checks whether cited passages support the generated statements |
| Confidence scoring | Combines retrieval, reranking, and citation support |
| Safe refusal | Avoids answering when evidence is weak or contradictory |

## Retrieval Pipeline

| Stage | Purpose |
|---|---|
| Parsing | Converts source files into clean text |
| Chunking | Produces retrievable semantic units |
| Dense indexing | Captures conceptual similarity |
| BM25 indexing | Captures lexical and exact-token relevance |
| Fusion | Combines independent rankings |
| Reranking | Selects the strongest final evidence |
| Generation | Produces an answer constrained by the evidence |
| Validation | Verifies citation support and confidence |

## Engineering Highlights

- Pluggable chunking strategies
- Hybrid lexical and semantic retrieval
- Reciprocal Rank Fusion
- Relevance reranking
- Duplicate and overlap filtering
- Source metadata preservation
- Citation-level support checks
- Low-confidence refusal
- Retrieval evaluation utilities
- FastAPI query service
- Streamlit exploration interface
- Containerised local deployment

## Technology Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| Retrieval | Dense embeddings and BM25 |
| Fusion | Reciprocal Rank Fusion |
| Validation | Pydantic |
| Document support | Text, Markdown, HTML, and PDF |
| Storage | Local indexes and structured metadata |
| Dashboard | Streamlit |
| Deployment | Docker |
| Testing | Pytest |

## Design Principles

1. Semantic retrieval and keyword retrieval solve different relevance problems.
2. Generated claims should remain traceable to source evidence.
3. Retrieval confidence should influence whether the system answers.
4. Metadata and citation integrity must survive every pipeline stage.
5. Unsupported responses are less useful than transparent refusals.

## Security

- Internal documents may contain confidential information.
- Document access controls should be applied before retrieval.
- Provider keys are stored outside version control.
- Sensitive documents should remain on approved infrastructure.
- Retrieved content should not bypass existing document permissions.

## License

This project is licensed under the [MIT License](LICENSE).

<div align="center">

**Hybrid RAG — precise retrieval, verifiable citations, and confidence-aware answers.**

</div>

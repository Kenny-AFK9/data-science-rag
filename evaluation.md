# RAG Evaluation

| Test | Expected result | Actual result | Status |
|---|---|---|---|
| ORBIT-17 learning rate | 0.037 with correct citation | 0.037 [S1] | Pass |
| ORBIT-17 batch size | Insufficient information | Insufficient information | Pass |
| ORBIT-731 learning rate | Insufficient information | Insufficient information | Pass |

The first two tests use synthetic demo documents.
The third test uses the private knowledge base.

Retrieval Hit@1 for the ORBIT-17 learning rate query: 1.

These initial tests do not establish overall system accuracy.

## Markdown-aware chunking: controlled retrieval benchmark

The fixed-size baseline (1,000 characters, 150-character overlap) was compared with Markdown-aware chunking using three synthetic notes. Both algorithms produced four chunks using the same multilingual E5 embedding model (384 dimensions) and separate indexes.

The benchmark used two equivalent questions in English and Russian. A joint hit requires the expected answer and the diagram reference to appear together in a single retrieved chunk.

| Metric | Fixed-size | Markdown-aware |
|---|---:|---:|
| Answer evidence at Top-1 | 0/2 | 2/2 |
| Joint hit at Top-1 | 0/2 | 2/2 |
| Joint hit at Top-3 | 0/2 | 2/2 |

Both algorithms retrieved the answer and diagram reference within Top-3, but only Markdown-aware chunking kept them together in one chunk. Both also passed the existing ORBIT-17 Top-1 smoke test.

### Reproduce

```bash
RAG_MODE=demo RAG_BENCHMARK=1 RAG_CHUNKER=fixed python create_embeddings.py
RAG_MODE=demo RAG_BENCHMARK=1 RAG_CHUNKER=markdown python create_embeddings.py
RAG_MODE=demo RAG_BENCHMARK=1 RAG_CHUNKER=fixed python evaluate_retrieval.py
RAG_MODE=demo RAG_BENCHMARK=1 RAG_CHUNKER=markdown python evaluate_retrieval.py
```

This targeted synthetic benchmark evaluates retrieval and preservation of related content, not answer generation or image rendering. The results do not establish improvement across the full knowledge base. Fixed-size chunking remains the default; the experimental indexes are isolated from existing indexes.

## Extended Retrieval Evaluation

The evaluation dataset contains 10 synthetic questions in English and Russian: 7 answerable questions and 3 unanswerable questions.

A retrieval hit requires both an accepted source and the expected evidence in the same chunk. Hit@1 and Hit@3 are calculated only on the 7 answerable questions.

| Metric | Fixed-size | Markdown-aware |
|---|---:|---:|
| Hit@1 | 5/7 (71.4%) | 7/7 (100.0%) |
| Hit@3 | 7/7 (100.0%) | 7/7 (100.0%) |

Markdown-aware chunking improved Hit@1 by 28.6 percentage points. For questions 1 and 2, fixed-size chunking retrieved the correct document but ranked a chunk without the expected evidence first.

### Limitations

- Small synthetic dataset covering three topics.
- The experiment measures retrieval, not answer generation quality.
- Unanswerable questions will be evaluated separately for abstention.

## Generation Evaluation

Seven answerable and three unanswerable questions were evaluated manually using Markdown-aware chunking and top_k=3.

| Metric | Result |
|---|---:|
| Core answer accuracy | 7/7 (100%) |
| Supporting citation for the core answer | 7/7 (100%) |
| Correct abstention | 3/3 (100%) |
| Average end-to-end latency (answerable) | 24.5 seconds |
| Average end-to-end latency (unanswerable) | 7.9 seconds |

### Observed faithfulness limitations

The model correctly answered all seven answerable questions. However, answers to questions 6 and 7 introduced additional details about parameter magnitudes and specific regularization methods that were not supported by the retrieved notes.

These results reflect core answer correctness, not complete factual grounding. The dataset is small and synthetic. Image rendering was not evaluated.

## Grounding and Image Validation Improvements

The system prompt was revised to prioritize grounded explanations and concise factual answers. A deterministic image-reference filter was also integrated into context preparation and generated answers.

| Metric | Initial prompt | Revised prompt + image filter |
|---|---:|---:|
| Core answer accuracy | 7/7 | 7/7 |
| Supporting citation for core answer | 7/7 | 7/7 |
| Correct abstention | 3/3 | 3/3 |
| Average end-to-end latency (answerable) | 24.50 s | 6.34 s |
| Average end-to-end latency (unanswerable) | 7.90 s | 4.89 s |

The revised pipeline reduced average answerable-query latency by approximately 74% on this small benchmark. Unsupported regularization details were no longer present in the evaluated answers, and no invented image URLs appeared in the returned responses.

### Image handling

- Added validation of generated image identifiers and common unsupported image-reference formats.
- Preserved existing Obsidian image support.
- Added support for basic local Markdown image references, including relative paths and encoded spaces.
- All eight image-format tests and existing image-validation tests passed.
- Tests verified rejection of missing images, external URLs, and paths outside the test corpus.

These results are limited to the tested synthetic dataset and image cases. They do not establish complete factual grounding, comprehensive Markdown support, or production-level performance.
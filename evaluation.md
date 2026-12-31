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
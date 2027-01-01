# Data Science RAG Assistant

A local retrieval-augmented generation (RAG) application designed to help users learn Data Science from a Markdown knowledge base.

## Features

- Semantic search over Markdown documents
- Multilingual questions and answers
- Source citations and similarity scores
- Educational explanations with formulas and examples
- Inline display of relevant Obsidian images
- Local LLM inference with Ollama
- Separate demo and private knowledge bases

## Architecture

```text
Markdown documents
    ↓
Text chunking and embeddings
    ↓
NumPy vector index
    ↓
Semantic retrieval (cosine similarity)
    ↓
Qwen via Ollama
    ↓
Answer, citations and images in Streamlit
```

## Tech Stack

Python 3.12, NumPy, PyTorch, Sentence Transformers, Ollama, Qwen 3.5, Streamlit.

## Quick Start

Install Python 3.12, uv and Ollama. Start Ollama, then run the following commands from the project directory:

```bash
uv venv --python 3.12 .rag-venv
source .rag-venv/bin/activate
uv pip install -r requirements.txt
ollama pull qwen3.5:9b
RAG_MODE=demo python create_embeddings.py
RAG_MODE=demo python -m streamlit run app.py --server.address 127.0.0.1
```

The demo uses synthetic documents and requires no private knowledge base. Open the local URL displayed in the terminal.

Example question: `What learning rate was used in ORBIT-17?`

## Evaluation

Initial tests cover retrieval ranking, grounded answers, citations and abstention when information is missing. See [evaluation.md](evaluation.md) for results.

## Current Limitations

This is a working MVP. Retrieval quality, Markdown-aware chunking, citation validation and image selection are areas for further improvement. Images are selected using surrounding text, not visual analysis.

Private notes and generated indexes are excluded from the repository.

## Automatic Index Updates

In private mode, the assistant detects Markdown note changes before retrieval and updates only new or modified embeddings. Deleted chunks are removed, and unchanged embeddings are reused.

The index is stored in an atomic `index_snapshot.npz` file. Existing legacy index files can be migrated automatically. Demo mode uses a fixed index by default; set `RAG_AUTO_UPDATE=1` to enable automatic updates.

## Author

Denis Silaev

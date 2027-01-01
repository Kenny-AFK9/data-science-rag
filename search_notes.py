import os
import json
import numpy as np
from config import MODE, INDEX_DIR
from index_manager import refresh_index, EMBEDDING_MODEL
from incremental_index import load_snapshot
from sentence_transformers import SentenceTransformer

# Enable automatic updates for the private knowledge base.
AUTO_UPDATE = os.getenv('RAG_AUTO_UPDATE', '1' if MODE == 'private' else '0') == '1'


# Load the saved index from either supported format.
def read_index():
    if (INDEX_DIR / 'index_snapshot.npz').exists():
        chunks, embeddings, _ = load_snapshot(INDEX_DIR)
    else:
        embeddings = np.load(INDEX_DIR / 'embeddings.npy', allow_pickle=False)
        with open(INDEX_DIR / 'chunks.json', encoding='utf-8') as file:
            chunks = json.load(file)

    if embeddings.ndim != 2 or len(embeddings) != len(chunks):
        raise ValueError('Invalid index data')
    return chunks, embeddings


# Load the local embedding model.
model = SentenceTransformer(
    EMBEDDING_MODEL,
    device='cpu',
    local_files_only=True
)


# Define a reusable retrieval function.
def retrieve(question, top_k=5):
    if AUTO_UPDATE:
        chunks, embeddings, recomputed = refresh_index(model)
        print(f'Recomputed chunks: {recomputed}')
    else:
        chunks, embeddings = read_index()

    query_embedding = model.encode(
        'query: ' + question,
        normalize_embeddings=True
    )

    scores = embeddings @ query_embedding
    indices = np.argsort(scores)[-top_k:][::-1]

    results = []
    for index in indices:
        result = chunks[index].copy()
        result['score'] = float(scores[index])
        results.append(result)

    return results


# Run a terminal test only when executed directly.
if __name__ == '__main__':
    question = input('Enter your question: ')
    results = retrieve(question)

    for result in results:
        print(f'\nTitle: {result["title"]}')
        print(f'Score: {result["score"]:.4f}')
        print(f'Text: {result["text"][:300]}')
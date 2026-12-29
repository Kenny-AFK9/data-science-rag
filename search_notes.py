# Import the required libraries
import json
import numpy as np
# Import the configured index directory
from config import INDEX_DIR
from sentence_transformers import SentenceTransformer

# Load the saved embeddings
embeddings = np.load(INDEX_DIR / 'embeddings.npy')

# Load the original chunks
with open(INDEX_DIR / 'chunks.json', encoding='utf-8') as file:
    chunks = json.load(file)

# Check that vectors and chunks have matching counts
assert len(embeddings) == len(chunks)

# Load the local embedding model
model = SentenceTransformer(
    'intfloat/multilingual-e5-small',
    device='cpu',
    local_files_only=True
)

# Define a reusable retrieval function
def retrieve(question, top_k=5):
    # Convert the question into a normalized vector
    query_embedding = model.encode(
        'query: ' + question,
        normalize_embeddings=True
    )

    # Compute similarity scores for all chunks
    scores = embeddings @ query_embedding

    # Select the indices of the most relevant chunks
    indices = np.argsort(scores)[-top_k:][::-1]

    # Collect the matching chunks and their scores
    results = []
    for index in indices:
        result = chunks[index].copy()
        result['score'] = float(scores[index])
        results.append(result)

    # Return the retrieved chunks
    return results

# Run a terminal test only when this file is executed directly
if __name__ == '__main__':
    question = input('Enter your question: ')
    results = retrieve(question)

    for result in results:
        print(f'\nTitle: {result["title"]}')
        print(f'Score: {result["score"]:.4f}')
        print(f'Text: {result["text"][:300]}')
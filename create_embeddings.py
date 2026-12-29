# Import libraries and project configuration
import json
import numpy as np
import torch
from config import INDEX_DIR
from sentence_transformers import SentenceTransformer
from chunk_notes import chunks

# Select the Apple GPU if available
DEVICE = 'mps' if torch.backends.mps.is_available() else 'cpu'

# Load the embedding model
model = SentenceTransformer(
    'intfloat/multilingual-e5-small',
    device=DEVICE
)

# Prepare all chunks with their titles
texts = [
    'passage: ' + chunk['title'] + '\n' + chunk['text']
    for chunk in chunks
]

# Convert all texts into normalized vectors in batches
embeddings = model.encode(
    texts,
    batch_size=16,
    normalize_embeddings=True,
    show_progress_bar=True
)

# Display the destination directory
print(f'Index directory: {INDEX_DIR}')

# Create the configured index directory
INDEX_DIR.mkdir(exist_ok=True)

# Save the numerical vectors
np.save(INDEX_DIR / 'embeddings.npy', embeddings)

# Save the original chunks and source metadata
with open(INDEX_DIR / 'chunks.json', 'w', encoding='utf-8') as file:
    json.dump(chunks, file, ensure_ascii=False)

# Display the result
print(f'Saved embeddings: {embeddings.shape}')
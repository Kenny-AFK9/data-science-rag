# Import documents and chunking settings
from load_notes import documents
from config import CHUNKER
from markdown_chunker import chunk_markdown

CHUNK_SIZE = 1000
OVERLAP = 150


# Fixed-size baseline
def chunk_fixed(text):
    result = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        result.append(text[start:end])

        if end == len(text):
            break

        start = end - OVERLAP

    return result


# Build chunks using the selected algorithm
chunks = []

for document in documents:
    text = document['text']

    if CHUNKER == 'markdown':
        parts = chunk_markdown(text, max_size=CHUNK_SIZE)
    else:
        parts = chunk_fixed(text)

    for part in parts:
        chunks.append({
            'title': document['title'],
            'path': document['path'],
            'text': part
        })

print(f'Created chunks: {len(chunks)} (algorithm: {CHUNKER})')
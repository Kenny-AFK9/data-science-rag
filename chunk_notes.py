# Import the loaded documents
from load_notes import documents

# Set the chunk size and overlap
CHUNK_SIZE = 1000
OVERLAP = 150

# Store chunks from all documents
chunks = []

# Iterate over all documents
for document in documents:
    # Get the current document text
    text = document['text']
    start = 0

    # Split the current document into chunks
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        # Save the chunk with its source metadata
        chunks.append({
            'title': document['title'],
            'path': document['path'],
            'text': text[start:end]
        })

        # Stop at the end of the current document
        if end == len(text):
            break

        # Move to the next chunk
        start = end - OVERLAP

# Display the total number of chunks
print(f'Created chunks: {len(chunks)}')
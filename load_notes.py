# Import the Path class
from pathlib import Path

# Import the configured notes directory
from config import NOTES_PATH

# Find all Markdown files recursively
files = sorted(NOTES_PATH.rglob('*.md'))

# Display the number of files
print(f'Found notes: {len(files)}')

# Create an empty list for documents
documents = []

# Process each Markdown file
for file in files:
    # Read the note content
    text = file.read_text(encoding='utf-8')

    # Skip empty notes
    if not text.strip():
        continue

    # Store the note and its metadata
    document = {
        'title': file.stem,
        'path': str(file.relative_to(NOTES_PATH)),
        'text': text
    }

    # Add the document to the list
    documents.append(document)

# Display the number of loaded documents
print(f'Loaded documents: {len(documents)}')
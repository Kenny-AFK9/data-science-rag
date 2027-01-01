from pathlib import Path
from config import NOTES_PATH


# Load Markdown documents on demand.
def load_documents(notes_path=NOTES_PATH):
    root = Path(notes_path)
    if not root.is_dir():
        raise FileNotFoundError(root)

    files = sorted(root.rglob('*.md'))
    print(f'Found notes: {len(files)}')
    documents = []

    for file in files:
        text = file.read_text(encoding='utf-8')
        if not text.strip():
            continue

        documents.append({
            'title': file.stem,
            'path': str(file.relative_to(root)),
            'text': text
        })

    print(f'Loaded documents: {len(documents)}')
    return documents


# Preserve compatibility with the existing chunking pipeline.
documents = load_documents()
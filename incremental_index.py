import numpy as np
import json
import os
import tempfile
from pathlib import Path
import hashlib

# Build the exact text used by the embedding model.
def embedding_text(chunk):
    return 'passage: ' + chunk['title'] + '\n' + chunk['text']


# Match new chunks to existing vectors.
def plan_updates(old_chunks, new_chunks):
    old_lookup = {
        embedding_text(chunk): index
        for index, chunk in enumerate(old_chunks)
    }

    return [
        old_lookup.get(embedding_text(chunk))
        for chunk in new_chunks
    ]

# Reuse existing embeddings and encode only new texts.
def update_vectors(old_chunks, old_embeddings, new_chunks, encode_texts):
    if old_embeddings.ndim != 2 or len(old_chunks) != len(old_embeddings):
        raise ValueError('Invalid existing embeddings')

    plan = plan_updates(old_chunks, new_chunks)
    dimension = old_embeddings.shape[1]
    result = np.empty((len(new_chunks), dimension), dtype=old_embeddings.dtype)
    new_positions = []

    for position, old_index in enumerate(plan):
        if old_index is None:
            new_positions.append(position)
        else:
            result[position] = old_embeddings[old_index]

    if new_positions:
        texts = [embedding_text(new_chunks[i]) for i in new_positions]
        encoded = np.asarray(encode_texts(texts))
        if encoded.shape != (len(new_positions), dimension):
            raise ValueError('Unexpected embedding shape')
        result[new_positions] = encoded

    return result, len(new_positions)

# Save chunks and embeddings as one atomic snapshot.
def save_snapshot(index_dir, chunks, embeddings, signature):
    if embeddings.ndim != 2 or len(chunks) != len(embeddings):
        raise ValueError('Invalid index snapshot')

    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(dir=index_dir, suffix='.npz', delete=False) as file:
        temporary_path = Path(file.name)

    try:
        metadata = json.dumps(chunks, ensure_ascii=False).encode('utf-8')
        np.savez(temporary_path, embeddings=embeddings, chunks=np.frombuffer(metadata, dtype=np.uint8), signature=signature)
        os.replace(temporary_path, index_dir / 'index_snapshot.npz')
    finally:
        temporary_path.unlink(missing_ok=True)


# Load a consistent snapshot.
def load_snapshot(index_dir):
    with np.load(Path(index_dir) / 'index_snapshot.npz', allow_pickle=False) as data:
        embeddings = data['embeddings']
        chunks = json.loads(data['chunks'].tobytes().decode('utf-8'))
        signature = str(data['signature'].item())

    if embeddings.ndim != 2 or len(chunks) != len(embeddings):
        raise ValueError('Invalid index snapshot')

    return chunks, embeddings, signature

# Calculate a deterministic fingerprint of the knowledge base.
def corpus_signature(notes_path, settings=''):
    root = Path(notes_path)
    if not root.is_dir():
        raise FileNotFoundError(root)

    digest = hashlib.sha256(settings.encode('utf-8'))
    for file in sorted(root.rglob('*.md')):
        relative_path = str(file.relative_to(root)).encode('utf-8')
        digest.update(hashlib.sha256(relative_path).digest())
        digest.update(hashlib.sha256(file.read_bytes()).digest())

    return digest.hexdigest()
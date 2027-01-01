import json
from pathlib import Path
import numpy as np
from config import NOTES_PATH, INDEX_DIR, CHUNKER
from load_notes import load_documents
from chunk_notes import build_chunks, CHUNK_SIZE, OVERLAP
from incremental_index import corpus_signature, update_vectors, save_snapshot, load_snapshot

EMBEDDING_MODEL = 'intfloat/multilingual-e5-small'


# Refresh an index only when its corpus changes.
def refresh_index(model, notes_path=NOTES_PATH, index_dir=INDEX_DIR, algorithm=CHUNKER):
    index_dir = Path(index_dir)
    settings = f'{EMBEDDING_MODEL}|{algorithm}|{CHUNK_SIZE}|{OVERLAP}|v1'
    signature = EMBEDDING_MODEL + '|' + corpus_signature(notes_path, settings)
    dimension = model.get_sentence_embedding_dimension()
    old_chunks = []
    old_embeddings = np.empty((0, dimension), dtype=np.float32)

    if (index_dir / 'index_snapshot.npz').exists():
        saved_chunks, saved_vectors, saved_signature = load_snapshot(index_dir)
        if saved_vectors.shape[1] == dimension and saved_signature.startswith(EMBEDDING_MODEL + '|'):
            if saved_signature == signature:
                return saved_chunks, saved_vectors, 0
            old_chunks, old_embeddings = saved_chunks, saved_vectors
    elif (index_dir / 'embeddings.npy').exists() and (index_dir / 'chunks.json').exists():
        old_embeddings = np.load(index_dir / 'embeddings.npy', allow_pickle=False)
        old_chunks = json.loads((index_dir / 'chunks.json').read_text(encoding='utf-8'))
        if old_embeddings.ndim != 2 or old_embeddings.shape[1] != dimension:
            raise ValueError('Incompatible legacy embeddings')

    new_chunks = build_chunks(load_documents(notes_path), algorithm)

    def encode_texts(texts):
        return model.encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=True)

    embeddings, recomputed = update_vectors(old_chunks, old_embeddings, new_chunks, encode_texts)

    if signature != EMBEDDING_MODEL + '|' + corpus_signature(notes_path, settings):
        raise RuntimeError('Notes changed during indexing. Please retry.')

    save_snapshot(index_dir, new_chunks, embeddings, signature)
    return new_chunks, embeddings, recomputed
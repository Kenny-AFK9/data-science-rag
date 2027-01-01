from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from sentence_transformers import SentenceTransformer
from index_manager import refresh_index, EMBEDDING_MODEL

model = SentenceTransformer(EMBEDDING_MODEL, device='cpu', local_files_only=True)

with TemporaryDirectory() as directory:
    root = Path(directory)
    notes = root / 'notes'
    index = root / 'index'
    notes.mkdir()
    (notes / 'a.md').write_text('Gradient direction', encoding='utf-8')
    (notes / 'b.md').write_text('Old learning rate', encoding='utf-8')

    chunks, vectors, count = refresh_index(model, notes, index, 'fixed')
    assert len(chunks) == 2 and count == 2
    original = vectors[0].copy()
    print('Initial indexing:', count)

    _, _, count = refresh_index(model, notes, index, 'fixed')
    assert count == 0
    print('Unchanged corpus:', count)

    (notes / 'b.md').write_text('Updated learning rate', encoding='utf-8')
    (notes / 'c.md').write_text('Regularization', encoding='utf-8')
    chunks, vectors, count = refresh_index(model, notes, index, 'fixed')
    assert len(chunks) == 3 and count == 2
    assert np.array_equal(vectors[0], original)
    print('Updated and added:', count)

    (notes / 'b.md').unlink()
    chunks, vectors, count = refresh_index(model, notes, index, 'fixed')
    assert [chunk['path'] for chunk in chunks] == ['a.md', 'c.md']
    assert count == 0
    print('Deletion:', count)

print('All index manager tests passed')
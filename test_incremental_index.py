from incremental_index import plan_updates

old_chunks = [
    {'title': 'A', 'path': 'a.md', 'text': 'Unchanged'},
    {'title': 'B', 'path': 'b.md', 'text': 'Old text'},
    {'title': 'C', 'path': 'c.md', 'text': 'Deleted'},
]

new_chunks = [
    {'title': 'B', 'path': 'b.md', 'text': 'Updated text'},
    {'title': 'A', 'path': 'folder/a.md', 'text': 'Unchanged'},
    {'title': 'D', 'path': 'd.md', 'text': 'New'},
]

plan = plan_updates(old_chunks, new_chunks)

assert plan == [None, 0, None]

print('Update plan:', plan)
print('All incremental planning tests passed')


import numpy as np
from incremental_index import update_vectors

old_embeddings = np.array([[1., 0.], [2., 0.], [3., 0.]])


def fake_encode(texts):
    assert len(texts) == 2
    return np.array([[10., 0.], [20., 0.]])


updated, count = update_vectors(old_chunks, old_embeddings, new_chunks, fake_encode)
assert count == 2
assert np.array_equal(updated, [[10., 0.], [1., 0.], [20., 0.]])

print('Updated vectors:', updated)
print('Recomputed chunks:', count)
print('All incremental vector tests passed')

from tempfile import TemporaryDirectory
from pathlib import Path
from incremental_index import save_snapshot, load_snapshot, corpus_signature

with TemporaryDirectory() as directory:
    root = Path(directory)
    note = root / 'test.md'
    note.write_text('Old text', encoding='utf-8')
    before = corpus_signature(root)
    note.write_text('New text', encoding='utf-8')
    after = corpus_signature(root)
    assert before != after

    save_snapshot(root, new_chunks, updated, after)
    saved_chunks, saved_vectors, saved_signature = load_snapshot(root)
    assert saved_chunks == new_chunks
    assert np.array_equal(saved_vectors, updated)
    assert saved_signature == after

print('All snapshot and signature tests passed')
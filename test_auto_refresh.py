from pathlib import Path
from tempfile import TemporaryDirectory
import search_notes
from index_manager import refresh_index

with TemporaryDirectory() as directory:
    root = Path(directory)
    notes = root / 'notes'
    index = root / 'index'
    notes.mkdir()
    note = notes / 'orbit.md'
    note.write_text('ORBIT-777 learning rate is 0.03', encoding='utf-8')
    counts = []

    def refresh_test_index(model):
        chunks, vectors, count = refresh_index(model, notes, index, 'fixed')
        counts.append(count)
        return chunks, vectors, count

    search_notes.refresh_index = refresh_test_index
    search_notes.AUTO_UPDATE = True

    question = 'What is the learning rate of ORBIT-777?'
    assert '0.03' in search_notes.retrieve(question, top_k=1)[0]['text']
    search_notes.retrieve(question, top_k=1)

    note.write_text('ORBIT-777 learning rate is 0.07', encoding='utf-8')
    assert '0.07' in search_notes.retrieve(question, top_k=1)[0]['text']

    note.unlink()
    assert search_notes.retrieve(question, top_k=1) == []
    assert counts == [1, 0, 1, 0]

print('Automatic refresh counts:', counts)
print('Automatic retrieval refresh passed')
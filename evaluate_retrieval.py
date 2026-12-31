# Load the benchmark configuration
from config import BENCHMARK, CHUNKER

if not BENCHMARK:
    raise ValueError('Enable RAG_BENCHMARK=1')

from search_notes import retrieve

# Define the expected evidence and diagram reference
EVIDENCE = 'The gradient points toward steepest ascent; the antigradient points toward steepest descent.'
DIAGRAM = '![[gradient_direction.png]]'

QUESTIONS = [
    'Which way do the gradient and antigradient point? Include the diagram.',
    'Куда направлены градиент и антиградиент? Покажи схему.'
]

print(f'Algorithm: {CHUNKER}')

for question in QUESTIONS:
    results = retrieve(question, top_k=3)
    print(f'\nQuestion: {question}')

    for k in (1, 3):
        selected = results[:k]
        evidence_hit = any(EVIDENCE in row['text'] for row in selected)
        diagram_hit = any(DIAGRAM in row['text'] for row in selected)
        joint_hit = any(EVIDENCE in row['text'] and DIAGRAM in row['text'] for row in selected)
        print(f'Top-{k}: evidence={evidence_hit}, diagram={diagram_hit}, joint={joint_hit}')

    for row in results:
        print(f"  {row['title']}: {row['score']:.4f}")
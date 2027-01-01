import json
from pathlib import Path
from config import BENCHMARK, CHUNKER, PROJECT_DIR

# Protect the private knowledge base
if not BENCHMARK:
    raise ValueError('Enable RAG_BENCHMARK=1')

from search_notes import retrieve

# Load evaluation cases
with open(PROJECT_DIR / 'evaluation_questions.json', encoding='utf-8') as file:
    cases = json.load(file)


def is_hit(results, valid_sources, evidence, k):
    for row in results[:k]:
        source = Path(row['path']).name
        evidence_found = evidence.casefold() in row['text'].casefold()
        if source in valid_sources and evidence_found:
            return True
    return False


# Evaluate answerable questions
answerable = [case for case in cases if case['expected_answer'] is not None]
hits = {1: 0, 3: 0}

print(f'Algorithm: {CHUNKER}')

for case in answerable:
    valid_sources = [case['expected_source']] + case.get('alternative_sources', [])
    results = retrieve(case['question'], top_k=3)
    print(f"\nQuestion {case['id']}: {case['question']}")
    print('Retrieved:', [Path(row['path']).name for row in results])

    for k in hits:
        hit = is_hit(results, valid_sources, case['expected_evidence'], k)
        hits[k] += int(hit)
        print(f'Hit@{k}: {hit}')

# Calculate summary metrics
print('\nEvaluation results:')
for k, count in hits.items():
    rate = count / len(answerable)
    print(f'Hit@{k}: {count}/{len(answerable)} ({rate:.1%})')
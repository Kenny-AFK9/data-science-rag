import argparse
import json
from pathlib import Path
from time import perf_counter
from config import BENCHMARK, CHUNKER, PROJECT_DIR

# Protect the private knowledge base
if not BENCHMARK:
    raise ValueError('Enable RAG_BENCHMARK=1')

from rag_assistant import ask

# Select the evaluation group
parser = argparse.ArgumentParser()
parser.add_argument('--group', choices=['answerable', 'unanswerable'], default='unanswerable')
args = parser.parse_args()

# Load test cases
with open(PROJECT_DIR / 'evaluation_questions.json', encoding='utf-8') as file:
    cases = json.load(file)

if args.group == 'answerable':
    selected = [case for case in cases if case['expected_answer'] is not None]
else:
    selected = [case for case in cases if case['expected_answer'] is None]

print(f'Algorithm: {CHUNKER}')
print(f'Group: {args.group}')

# Generate and inspect answers
for case in selected:
    print(f"\nQuestion {case['id']}: {case['question']}", flush=True)
    start = perf_counter()
    answer, sources = ask(case['question'], top_k=3)
    elapsed = perf_counter() - start

    print('\nExpected answer:', case['expected_answer'])
    print('\nGenerated answer:')
    print(answer)
    print('\nRetrieved sources:')

    for i, row in enumerate(sources, start=1):
        source = Path(row['path']).name
        if case['expected_answer'] is not None:
            valid_sources = [case['expected_source']] + case.get('alternative_sources', [])
            gold = source in valid_sources and case['expected_evidence'].casefold() in row['text'].casefold()
            print(f'[S{i}] {source} | Gold evidence: {gold}')
        else:
            print(f'[S{i}] {source}')

    print(f'Elapsed: {elapsed:.2f} seconds')
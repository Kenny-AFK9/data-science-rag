# Import the required libraries
import os
from pathlib import Path

# Locate the project directory
PROJECT_DIR = Path(__file__).resolve().parent

# Read the current RAG mode
MODE = os.getenv('RAG_MODE', 'private')

# Set paths for the demo knowledge base
if MODE == 'demo':
    NOTES_PATH = PROJECT_DIR / 'demo_notes'
    INDEX_DIR = PROJECT_DIR / 'demo_index_data'

# Set paths for the private knowledge base
elif MODE == 'private':
    NOTES_PATH = PROJECT_DIR.parent / 'First_RAG'
    INDEX_DIR = PROJECT_DIR / 'index_data'

# Raise an error if the mode is invalid
else:
    raise ValueError(f'Unknown RAG mode: {MODE}')


# Select the chunking algorithm
CHUNKER = os.getenv('RAG_CHUNKER', 'fixed')

# Validate the selected algorithm
if CHUNKER not in ('fixed', 'markdown'):
    raise ValueError(f'Unknown chunker: {CHUNKER}')

# Isolate the experimental index
if CHUNKER == 'markdown':
    if MODE != 'demo':
        raise ValueError('Markdown chunking is experimental and demo-only')
    INDEX_DIR = PROJECT_DIR / 'demo_index_data_markdown'


# Configure an isolated retrieval benchmark
BENCHMARK = os.getenv('RAG_BENCHMARK', '0') == '1'

if BENCHMARK:
    if MODE != 'demo':
        raise ValueError('Benchmark requires demo mode')
    NOTES_PATH = PROJECT_DIR / 'benchmark_notes'
    INDEX_DIR = PROJECT_DIR / f'benchmark_index_{CHUNKER}'
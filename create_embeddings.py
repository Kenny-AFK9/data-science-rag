import torch
from sentence_transformers import SentenceTransformer
from config import INDEX_DIR
from index_manager import refresh_index, EMBEDDING_MODEL


if __name__ == '__main__':
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    model = SentenceTransformer(EMBEDDING_MODEL, device=device)
    chunks, embeddings, recomputed = refresh_index(model)

    print(f'Index directory: {INDEX_DIR}')
    print(f'Saved embeddings: {embeddings.shape}')
    print(f'Recomputed chunks: {recomputed}')
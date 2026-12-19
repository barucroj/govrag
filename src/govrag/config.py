"""Project-wide configuration constants."""

# Ollama model used to embed chunks and queries.
EMBEDDING_MODEL = "embeddinggemma-2"

# Length of each embedding vector returned by EMBEDDING_MODEL.
# Verified by tests/test_embedding_dimension.py. If that test fails, update
# this value to the size it reports, then rebuild the index.
EMBEDDING_DIM = 768

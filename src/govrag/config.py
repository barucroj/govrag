"""Project-wide configuration constants."""

# Ollama model that writes the answers.
GENERATION_MODEL = "qwen3.5:4b"

# Ollama model used to embed chunks and queries.
EMBEDDING_MODEL = "embeddinggemma-2"

# Length of each embedding vector returned by EMBEDDING_MODEL.
# Verified by tests/test_embedding_dimension.py. If that test fails, update
# this value to the size it reports, then rebuild the index.
EMBEDDING_DIM = 768

# Multiplies the similarity of recital chunks: recitals explain a regulation but
# are not the binding rule. Chosen on a small question set; re-check when it grows.
RECITAL_WEIGHT = 0.97

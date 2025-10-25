# Quick Start Guide

This guide helps you get started with the ChromaVectorStore service.

## Prerequisites

- Python 3.8 or higher
- pip

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

The first time you use the service, it will automatically download the sentence-transformers model (~90MB).

## Basic Usage

### 1. Import and Initialize

```python
from app.services.vector_store import ChromaVectorStore

# Create a vector store instance
store = ChromaVectorStore(
    persist_directory="./chroma_data",  # Where to store data
    collection_name="my_docs",          # Collection name
    embedding_model="sentence-transformers/all-MiniLM-L6-v2"  # Default model
)
```

### 2. Add Documents

```python
# Add a single sentence
doc_id = store.add_sentence(
    text="Python is a versatile programming language.",
    metadata={"category": "programming", "language": "en"}
)
print(f"Added document with ID: {doc_id}")

# Add multiple sentences at once
texts = [
    "Machine learning is a subset of AI.",
    "Natural language processing enables computers to understand text.",
    "Deep learning uses neural networks."
]
metadatas = [
    {"category": "ml", "language": "en"},
    {"category": "nlp", "language": "en"},
    {"category": "ml", "language": "en"}
]
ids = store.add_sentences(texts=texts, metadatas=metadatas)
print(f"Added {len(ids)} documents")
```

### 3. Query Similar Documents

```python
# Find similar documents
results = store.query(
    query_text="What is artificial intelligence?",
    n_results=3  # Return top 3 matches
)

# Display results
for i, (doc_id, text, distance) in enumerate(
    zip(results["ids"], results["documents"], results["distances"])
):
    metadata = results["metadatas"][i]
    print(f"{i+1}. [{doc_id[:8]}] {text}")
    print(f"   Distance: {distance:.4f} | Metadata: {metadata}\n")
```

### 4. List All Documents

```python
# Get all documents
all_docs = store.list_sentences()
print(f"Total documents: {len(all_docs['ids'])}")

# List with pagination
first_10 = store.list_sentences(limit=10, offset=0)
```

### 5. Filter by Metadata

```python
# Query with metadata filter
ml_results = store.query(
    query_text="learning algorithms",
    n_results=5,
    where={"category": "ml"}  # Only return ML documents
)

# List with metadata filter
ml_docs = store.list_sentences(where={"category": "ml"})
```

### 6. Count Documents

```python
count = store.count()
print(f"Total documents in collection: {count}")
```

### 7. Delete Documents

```python
# Delete by ID
store.delete_sentence(doc_id)

# Delete by metadata filter
store.delete_sentences(where={"category": "outdated"})
```

### 8. Persistence

The data is automatically persisted to disk. You can restart your Python session and reload the data:

```python
# Session 1
store1 = ChromaVectorStore(persist_directory="./chroma_data")
store1.add_sentence("Important data")

# Session 2 (later, different process)
store2 = ChromaVectorStore(persist_directory="./chroma_data")
docs = store2.list_sentences()  # The data is still there!
```

## Multilingual Support

The default model supports multiple languages including English and Chinese:

```python
# Add Chinese text
store.add_sentence(
    text="人工智能正在改变世界。",
    metadata={"language": "zh"}
)

# Query in Chinese
results = store.query(query_text="人工智能技术", n_results=3)
```

## Complete Example

```python
from app.services.vector_store import ChromaVectorStore

# Initialize
store = ChromaVectorStore()

# Add some data
texts = [
    "The quick brown fox jumps over the lazy dog.",
    "Python is great for data science.",
    "Machine learning models process data.",
]
store.add_sentences(texts)

# Query
results = store.query("programming languages", n_results=2)

# Print results
for text, distance in zip(results["documents"], results["distances"]):
    print(f"{text} (distance: {distance:.4f})")
```

## Running the Example Script

Try the included example:

```bash
python example_usage.py
```

This demonstrates all features with both English and Chinese text.

## Troubleshooting

### Model Download Issues
If the model fails to download, check your internet connection. The model is cached after the first download.

### Permission Errors
Ensure you have write permissions in the `persist_directory`.

### Memory Issues
The default model is lightweight (~90MB). For larger collections, consider batch processing.

## Next Steps

- Read the [README.md](README.md) for detailed API documentation
- Check [example_usage.py](example_usage.py) for comprehensive examples
- Explore different embedding models from sentence-transformers
- Implement application-specific metadata schemas

# chroma-vector-service

A reusable ChromaDB integration layer for vector storage and semantic search with multilingual support.

## Features

- **Persistent Vector Storage**: Uses ChromaDB's PersistentClient to store embeddings on disk
- **Automatic Text Embedding**: Leverages SentenceTransformer models for text-to-vector conversion
- **Multilingual Support**: Default model supports English and Chinese text
- **Stable ID Generation**: Automatically generates deterministic IDs based on content hash
- **Rich Querying**: Similarity search with metadata filtering
- **Idempotent Operations**: Safe collection initialization and reuse
- **Error Handling & Logging**: Comprehensive logging for debugging and monitoring

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```python
from app.services.vector_store import ChromaVectorStore

# Initialize the vector store
store = ChromaVectorStore(
    persist_directory="./chroma_data",
    collection_name="my_collection",
    embedding_model="sentence-transformers/all-MiniLM-L6-v2"
)

# Add a single sentence
doc_id = store.add_sentence(
    text="Python is a great programming language.",
    metadata={"language": "en", "category": "programming"}
)

# Add multiple sentences
ids = store.add_sentences(
    texts=["Hello world", "Machine learning is fascinating"],
    metadatas=[{"type": "greeting"}, {"type": "technical"}]
)

# List all sentences
all_docs = store.list_sentences()
print(f"Total documents: {len(all_docs['ids'])}")

# Query similar sentences
results = store.query(
    query_text="What is a good programming language?",
    n_results=5
)

for doc_id, text, distance in zip(results["ids"], results["documents"], results["distances"]):
    print(f"[{doc_id}] {text} (distance: {distance})")

# Count documents
count = store.count()
print(f"Total: {count}")
```

## API Reference

### ChromaVectorStore

#### `__init__(persist_directory, collection_name, embedding_model)`

Initialize the vector store.

- **persist_directory** (Optional[str]): Directory path for persistent storage. Defaults to `./chroma_data`
- **collection_name** (str): Name of the ChromaDB collection. Defaults to `default_collection`
- **embedding_model** (str): Sentence transformer model name. Defaults to `sentence-transformers/all-MiniLM-L6-v2`

#### `add_sentence(text, metadata, id)`

Add a single sentence to the collection.

- **text** (str): The text to add
- **metadata** (Optional[Dict]): Optional metadata dictionary
- **id** (Optional[str]): Optional custom ID (auto-generated if not provided)
- **Returns**: Document ID (str)

#### `add_sentences(texts, metadatas, ids)`

Add multiple sentences to the collection.

- **texts** (List[str]): List of texts to add
- **metadatas** (Optional[List[Dict]]): Optional list of metadata dictionaries
- **ids** (Optional[List[str]]): Optional list of custom IDs
- **Returns**: List of document IDs (List[str])

#### `list_sentences(limit, offset, where, where_document)`

List sentences from the collection.

- **limit** (Optional[int]): Maximum number of results
- **offset** (int): Number of results to skip. Defaults to 0
- **where** (Optional[Dict]): Metadata filter
- **where_document** (Optional[Dict]): Document content filter
- **Returns**: Dictionary with ids, documents, metadatas, embeddings

#### `query(query_text, n_results, where, where_document)`

Perform similarity search.

- **query_text** (str): Query text
- **n_results** (int): Number of results to return. Defaults to 10
- **where** (Optional[Dict]): Metadata filter
- **where_document** (Optional[Dict]): Document content filter
- **Returns**: Dictionary with ids, documents, metadatas, distances

#### `delete_sentence(id)`

Delete a single sentence by ID.

#### `delete_sentences(ids, where, where_document)`

Delete multiple sentences by IDs or filters.

#### `count()`

Get the total number of documents in the collection.

- **Returns**: Count (int)

#### `reset_collection()`

Delete and reset the collection.

## Example

Run the example script to see the service in action:

```bash
python example_usage.py
```

This will demonstrate:
- Adding English and Chinese sentences
- Listing stored documents
- Performing similarity queries
- Filtering by metadata
- Verifying persistence across runs

## Multilingual Support

The default model `all-MiniLM-L6-v2` supports multiple languages including English and Chinese. The model is downloaded automatically on first use and cached locally.

## Data Persistence

All vectors and metadata are persisted to disk in the specified `persist_directory`. Data survives process restarts and can be accessed across multiple Python sessions.
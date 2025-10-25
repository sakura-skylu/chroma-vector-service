#!/usr/bin/env python3
"""
Example usage script for the ChromaVectorStore service.
This demonstrates adding, listing, and querying sentences with multilingual support.
"""

import logging

from app.services.vector_store import ChromaVectorStore

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    logger.info("=== ChromaVectorStore Example Usage ===")
    
    store = ChromaVectorStore(
        persist_directory="./chroma_data",
        collection_name="demo_collection",
        embedding_model="sentence-transformers/all-MiniLM-L6-v2"
    )
    
    logger.info("\n1. Adding English sentences...")
    english_texts = [
        "The quick brown fox jumps over the lazy dog.",
        "Python is a great programming language for data science.",
        "Machine learning models can process natural language.",
    ]
    
    english_ids = store.add_sentences(
        texts=english_texts,
        metadatas=[
            {"language": "en", "category": "test"},
            {"language": "en", "category": "programming"},
            {"language": "en", "category": "ml"},
        ]
    )
    logger.info(f"Added English sentences with IDs: {english_ids}")
    
    logger.info("\n2. Adding Chinese sentences...")
    chinese_texts = [
        "今天天气很好。",
        "我喜欢学习编程。",
        "机器学习是人工智能的一个重要分支。",
    ]
    
    chinese_ids = store.add_sentences(
        texts=chinese_texts,
        metadatas=[
            {"language": "zh", "category": "weather"},
            {"language": "zh", "category": "programming"},
            {"language": "zh", "category": "ml"},
        ]
    )
    logger.info(f"Added Chinese sentences with IDs: {chinese_ids}")
    
    logger.info("\n3. Adding a single sentence...")
    single_id = store.add_sentence(
        text="Artificial intelligence is transforming the world.",
        metadata={"language": "en", "category": "ai"}
    )
    logger.info(f"Added single sentence with ID: {single_id}")
    
    logger.info("\n4. Counting total documents...")
    count = store.count()
    logger.info(f"Total documents in collection: {count}")
    
    logger.info("\n5. Listing all sentences...")
    all_sentences = store.list_sentences()
    for i, (doc_id, text) in enumerate(zip(all_sentences["ids"], all_sentences["documents"])):
        metadata = all_sentences["metadatas"][i] if all_sentences["metadatas"] else {}
        logger.info(f"  [{doc_id[:8]}...] {text[:50]}... | {metadata}")
    
    logger.info("\n6. Querying similar sentences (English query)...")
    results = store.query(
        query_text="What is a good programming language?",
        n_results=3
    )
    logger.info("Query: 'What is a good programming language?'")
    for i, (doc_id, text, distance) in enumerate(zip(results["ids"], results["documents"], results["distances"])):
        metadata = results["metadatas"][i] if results["metadatas"] else {}
        logger.info(f"  {i+1}. [{doc_id[:8]}...] (distance: {distance:.4f}) {text[:50]}... | {metadata}")
    
    logger.info("\n7. Querying similar sentences (Chinese query)...")
    results = store.query(
        query_text="编程语言",
        n_results=3
    )
    logger.info("Query: '编程语言'")
    for i, (doc_id, text, distance) in enumerate(zip(results["ids"], results["documents"], results["distances"])):
        metadata = results["metadatas"][i] if results["metadatas"] else {}
        logger.info(f"  {i+1}. [{doc_id[:8]}...] (distance: {distance:.4f}) {text[:50]}... | {metadata}")
    
    logger.info("\n8. Filtering by metadata...")
    ml_sentences = store.list_sentences(where={"category": "ml"})
    logger.info(f"Found {len(ml_sentences['ids'])} ML-related sentences:")
    for doc_id, text in zip(ml_sentences["ids"], ml_sentences["documents"]):
        logger.info(f"  [{doc_id[:8]}...] {text}")
    
    logger.info("\n9. Testing persistence...")
    logger.info("Creating a new store instance to verify persistence...")
    store2 = ChromaVectorStore(
        persist_directory="./chroma_data",
        collection_name="demo_collection"
    )
    count2 = store2.count()
    logger.info(f"Count from new instance: {count2}")
    logger.info(f"Persistence verified: {count == count2}")
    
    logger.info("\n=== Example completed successfully! ===")


if __name__ == "__main__":
    main()

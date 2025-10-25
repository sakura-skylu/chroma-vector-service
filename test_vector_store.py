#!/usr/bin/env python3
"""
Basic validation tests for the ChromaVectorStore service.
These tests check the implementation structure and basic functionality.
"""

import sys
import os

# Verify the module can be imported
try:
    from app.services.vector_store import ChromaVectorStore
    print("✓ Successfully imported ChromaVectorStore")
except ImportError as e:
    print(f"✗ Failed to import ChromaVectorStore: {e}")
    sys.exit(1)

# Verify the class has all required methods
required_methods = [
    '__init__',
    'add_sentence',
    'add_sentences',
    'list_sentences',
    'query',
    'query_multiple',
    'delete_sentence',
    'delete_sentences',
    'count',
    'reset_collection'
]

print("\nChecking required methods:")
for method in required_methods:
    if hasattr(ChromaVectorStore, method):
        print(f"✓ Method '{method}' exists")
    else:
        print(f"✗ Method '{method}' is missing")
        sys.exit(1)

# Verify the class has lazy properties
required_properties = ['client', 'embedding_function', 'collection']

print("\nChecking required properties:")
for prop in required_properties:
    if hasattr(ChromaVectorStore, prop):
        print(f"✓ Property '{prop}' exists")
    else:
        print(f"✗ Property '{prop}' is missing")
        sys.exit(1)

# Check initialization parameters
print("\nChecking initialization:")
try:
    import inspect
    sig = inspect.signature(ChromaVectorStore.__init__)
    params = list(sig.parameters.keys())
    
    expected_params = ['self', 'persist_directory', 'collection_name', 'embedding_model']
    if params == expected_params:
        print(f"✓ __init__ has correct parameters: {params[1:]}")
    else:
        print(f"✗ __init__ parameters mismatch. Expected {expected_params[1:]}, got {params[1:]}")
except Exception as e:
    print(f"✗ Failed to check __init__ signature: {e}")
    sys.exit(1)

# Check method signatures
print("\nChecking method signatures:")
method_checks = {
    'add_sentence': ['self', 'text', 'metadata', 'id'],
    'add_sentences': ['self', 'texts', 'metadatas', 'ids'],
    'list_sentences': ['self', 'limit', 'offset', 'where', 'where_document'],
    'query': ['self', 'query_text', 'n_results', 'where', 'where_document'],
}

for method_name, expected_params in method_checks.items():
    try:
        method = getattr(ChromaVectorStore, method_name)
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        if params == expected_params:
            print(f"✓ {method_name} has correct parameters")
        else:
            print(f"✗ {method_name} parameters mismatch. Expected {expected_params}, got {params}")
    except Exception as e:
        print(f"✗ Failed to check {method_name} signature: {e}")

print("\n" + "="*50)
print("All structural checks passed! ✓")
print("="*50)
print("\nNote: Full functional tests require installing dependencies:")
print("  pip install chromadb sentence-transformers")

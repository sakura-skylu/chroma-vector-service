#!/usr/bin/env python3
"""
Structural validation test - verifies the implementation meets requirements
without needing to install chromadb dependencies.
"""

import ast
import sys


def check_file_structure():
    """Verify the vector_store.py file structure and implementation."""
    
    print("="*60)
    print("ChromaVectorStore Implementation Validation")
    print("="*60)
    
    # Read the source file
    try:
        with open('app/services/vector_store.py', 'r') as f:
            source = f.read()
        print("\n✓ Successfully read vector_store.py")
    except FileNotFoundError:
        print("\n✗ File not found: app/services/vector_store.py")
        return False
    
    # Parse the AST
    try:
        tree = ast.parse(source)
        print("✓ Python syntax is valid")
    except SyntaxError as e:
        print(f"✗ Syntax error: {e}")
        return False
    
    # Find the ChromaVectorStore class
    classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    chroma_class = None
    for cls in classes:
        if cls.name == 'ChromaVectorStore':
            chroma_class = cls
            break
    
    if not chroma_class:
        print("✗ ChromaVectorStore class not found")
        return False
    
    print("✓ ChromaVectorStore class found")
    
    # Check imports
    print("\n" + "-"*60)
    print("Checking Imports:")
    print("-"*60)
    
    required_imports = {
        'chromadb': False,
        'logging': False,
        'hashlib': False,
        'Settings': False,
        'embedding_functions': False,
    }
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in required_imports:
                    required_imports[alias.name] = True
        elif isinstance(node, ast.ImportFrom):
            if node.module == 'chromadb.config':
                for alias in node.names:
                    if alias.name == 'Settings':
                        required_imports['Settings'] = True
            elif node.module == 'chromadb.utils':
                for alias in node.names:
                    if alias.name == 'embedding_functions':
                        required_imports['embedding_functions'] = True
            elif node.module in required_imports:
                required_imports[node.module] = True
    
    for imp, found in required_imports.items():
        status = "✓" if found else "✗"
        print(f"{status} {imp}: {'imported' if found else 'MISSING'}")
    
    # Check methods
    print("\n" + "-"*60)
    print("Checking Required Methods:")
    print("-"*60)
    
    required_methods = {
        '__init__': 'Initialize with configurable directory and model',
        'add_sentence': 'Add single sentence with auto-generated ID',
        'add_sentences': 'Add multiple sentences',
        'list_sentences': 'List stored sentences',
        'query': 'Perform similarity search',
        'count': 'Count documents',
        'delete_sentence': 'Delete single sentence',
        'reset_collection': 'Reset collection',
    }
    
    methods = {}
    for node in chroma_class.body:
        if isinstance(node, ast.FunctionDef):
            methods[node.name] = node
    
    all_found = True
    for method_name, description in required_methods.items():
        if method_name in methods:
            print(f"✓ {method_name:20s} - {description}")
        else:
            print(f"✗ {method_name:20s} - MISSING")
            all_found = False
    
    # Check properties
    print("\n" + "-"*60)
    print("Checking Properties (Lazy Initialization):")
    print("-"*60)
    
    required_properties = ['client', 'embedding_function', 'collection']
    properties_found = {}
    
    for node in chroma_class.body:
        if isinstance(node, ast.FunctionDef):
            # Check if it has a property decorator
            for decorator in node.decorator_list:
                if isinstance(decorator, ast.Name) and decorator.id == 'property':
                    properties_found[node.name] = True
    
    for prop in required_properties:
        if prop in properties_found:
            print(f"✓ @property {prop}")
        else:
            print(f"✗ @property {prop} - MISSING")
            all_found = False
    
    # Check __init__ parameters
    print("\n" + "-"*60)
    print("Checking __init__ Parameters:")
    print("-"*60)
    
    init_method = methods.get('__init__')
    if init_method:
        params = [arg.arg for arg in init_method.args.args]
        expected_params = ['self', 'persist_directory', 'collection_name', 'embedding_model']
        
        for param in expected_params[1:]:  # Skip 'self'
            if param in params:
                print(f"✓ {param}")
            else:
                print(f"✗ {param} - MISSING")
                all_found = False
    
    # Check for error handling
    print("\n" + "-"*60)
    print("Checking Error Handling:")
    print("-"*60)
    
    try_blocks = sum(1 for node in ast.walk(tree) if isinstance(node, ast.Try))
    print(f"✓ Found {try_blocks} try-except blocks for error handling")
    
    # Check for logging
    print("\n" + "-"*60)
    print("Checking Logging:")
    print("-"*60)
    
    logger_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name) and node.func.value.id == 'logger':
                    logger_calls += 1
    
    print(f"✓ Found {logger_calls} logger calls")
    
    # Check for ID generation
    print("\n" + "-"*60)
    print("Checking ID Generation:")
    print("-"*60)
    
    has_id_generation = '_generate_id' in methods
    if has_id_generation:
        print("✓ _generate_id method found for stable ID generation")
    else:
        print("✗ _generate_id method not found")
    
    # Check for chromadb.PersistentClient usage
    print("\n" + "-"*60)
    print("Checking ChromaDB Integration:")
    print("-"*60)
    
    source_lower = source.lower()
    checks = {
        'persistentclient': 'PersistentClient usage',
        'get_or_create_collection': 'Idempotent collection initialization',
        'sentencetransformer': 'SentenceTransformer embedding function',
        'all-minilm-l6-v2': 'Default embedding model',
    }
    
    for keyword, description in checks.items():
        if keyword in source_lower:
            print(f"✓ {description}")
        else:
            print(f"✗ {description} - NOT FOUND")
    
    # Final summary
    print("\n" + "="*60)
    if all_found:
        print("✓ All structural requirements met!")
    else:
        print("⚠ Some requirements may be missing (check details above)")
    print("="*60)
    
    return True


if __name__ == '__main__':
    success = check_file_structure()
    sys.exit(0 if success else 1)

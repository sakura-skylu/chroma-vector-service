import hashlib
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

logger = logging.getLogger(__name__)


class ChromaVectorStore:
    def __init__(
        self,
        persist_directory: Optional[str] = None,
        collection_name: str = "default_collection",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
    ):
        self.persist_directory = persist_directory or os.path.join(
            os.getcwd(), "chroma_data"
        )
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        self._client = None
        self._collection = None
        self._embedding_function = None
        
        logger.info(
            f"Initializing ChromaVectorStore with persist_directory={self.persist_directory}, "
            f"collection_name={collection_name}, embedding_model={embedding_model}"
        )
    
    @property
    def client(self) -> chromadb.PersistentClient:
        if self._client is None:
            try:
                self._client = chromadb.PersistentClient(
                    path=self.persist_directory,
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True,
                    )
                )
                logger.info(f"ChromaDB client initialized at {self.persist_directory}")
            except Exception as e:
                logger.error(f"Failed to initialize ChromaDB client: {e}")
                raise
        return self._client
    
    @property
    def embedding_function(self) -> embedding_functions.SentenceTransformerEmbeddingFunction:
        if self._embedding_function is None:
            try:
                self._embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
                    model_name=self.embedding_model
                )
                logger.info(f"Embedding function initialized with model {self.embedding_model}")
            except Exception as e:
                logger.error(f"Failed to initialize embedding function: {e}")
                raise
        return self._embedding_function
    
    @property
    def collection(self) -> chromadb.Collection:
        if self._collection is None:
            try:
                self._collection = self.client.get_or_create_collection(
                    name=self.collection_name,
                    embedding_function=self.embedding_function,
                    metadata={"hnsw:space": "cosine"}
                )
                logger.info(f"Collection '{self.collection_name}' initialized")
            except Exception as e:
                logger.error(f"Failed to initialize collection: {e}")
                raise
        return self._collection
    
    def _generate_id(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        content = text
        if metadata:
            content += str(sorted(metadata.items()))
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def add_sentence(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        id: Optional[str] = None
    ) -> str:
        try:
            document_id = id or self._generate_id(text, metadata)
            
            self.collection.add(
                documents=[text],
                metadatas=[metadata] if metadata else None,
                ids=[document_id]
            )
            
            logger.info(f"Added sentence with ID {document_id}")
            return document_id
        except Exception as e:
            logger.error(f"Failed to add sentence: {e}")
            raise
    
    def add_sentences(
        self,
        texts: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> List[str]:
        try:
            if not texts:
                logger.warning("No texts provided to add_sentences")
                return []
            
            if ids is None:
                if metadatas:
                    ids = [
                        self._generate_id(text, metadata)
                        for text, metadata in zip(texts, metadatas)
                    ]
                else:
                    ids = [self._generate_id(text) for text in texts]
            
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(texts)} sentences")
            return ids
        except Exception as e:
            logger.error(f"Failed to add sentences: {e}")
            raise
    
    def list_sentences(
        self,
        limit: Optional[int] = None,
        offset: int = 0,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        try:
            results = self.collection.get(
                limit=limit,
                offset=offset,
                where=where,
                where_document=where_document,
                include=["documents", "metadatas", "embeddings"]
            )
            
            logger.info(
                f"Retrieved {len(results['ids'])} sentences "
                f"(limit={limit}, offset={offset})"
            )
            return results
        except Exception as e:
            logger.error(f"Failed to list sentences: {e}")
            raise
    
    def query(
        self,
        query_text: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where,
                where_document=where_document,
                include=["documents", "metadatas", "distances"]
            )
            
            logger.info(
                f"Query completed, returned {len(results['ids'][0])} results"
            )
            return {
                "ids": results["ids"][0],
                "documents": results["documents"][0],
                "metadatas": results["metadatas"][0],
                "distances": results["distances"][0]
            }
        except Exception as e:
            logger.error(f"Failed to query: {e}")
            raise
    
    def query_multiple(
        self,
        query_texts: List[str],
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        try:
            results = self.collection.query(
                query_texts=query_texts,
                n_results=n_results,
                where=where,
                where_document=where_document,
                include=["documents", "metadatas", "distances"]
            )
            
            query_results = []
            for i in range(len(query_texts)):
                query_results.append({
                    "ids": results["ids"][i],
                    "documents": results["documents"][i],
                    "metadatas": results["metadatas"][i],
                    "distances": results["distances"][i]
                })
            
            logger.info(
                f"Batch query completed for {len(query_texts)} queries"
            )
            return query_results
        except Exception as e:
            logger.error(f"Failed to query multiple: {e}")
            raise
    
    def delete_sentence(self, id: str) -> None:
        try:
            self.collection.delete(ids=[id])
            logger.info(f"Deleted sentence with ID {id}")
        except Exception as e:
            logger.error(f"Failed to delete sentence: {e}")
            raise
    
    def delete_sentences(
        self,
        ids: Optional[List[str]] = None,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None
    ) -> None:
        try:
            self.collection.delete(
                ids=ids,
                where=where,
                where_document=where_document
            )
            logger.info(f"Deleted sentences")
        except Exception as e:
            logger.error(f"Failed to delete sentences: {e}")
            raise
    
    def count(self) -> int:
        try:
            count = self.collection.count()
            logger.info(f"Collection contains {count} documents")
            return count
        except Exception as e:
            logger.error(f"Failed to count documents: {e}")
            raise
    
    def reset_collection(self) -> None:
        try:
            self.client.delete_collection(name=self.collection_name)
            self._collection = None
            logger.info(f"Collection '{self.collection_name}' reset")
        except Exception as e:
            logger.error(f"Failed to reset collection: {e}")
            raise

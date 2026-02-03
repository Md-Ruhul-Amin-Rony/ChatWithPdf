import os
import pickle
from typing import List, Dict, Optional
import numpy as np
import openai
from pathlib import Path
import faiss
from config import settings

class VectorStoreService:
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.vector_stores = {}  # In-memory cache of loaded stores
        self.store_path = Path(settings.VECTOR_STORE_PATH)
        self.store_path.mkdir(exist_ok=True)
    
    def create_vector_store(self, document_id: int, chunks: List[Dict], filename: str):
        """
        Create a vector store for a document and persist it
        
        Args:
            document_id: ID of the document
            chunks: List of text chunks with metadata
            filename: Name of the document
        """
        # Extract texts for embedding
        texts = [chunk["text"] for chunk in chunks]
        
        # Generate embeddings
        embeddings = self._get_embeddings(texts)
        
        # Create FAISS index
        dimension = len(embeddings[0])
        index = faiss.IndexFlatL2(dimension)
        
        # Add embeddings to index
        embeddings_array = np.array(embeddings).astype('float32')
        index.add(embeddings_array)
        
        # Store in memory
        self.vector_stores[document_id] = {
            "index": index,
            "chunks": chunks,
            "filename": filename
        }
        
        # Persist to disk
        self._save_vector_store(document_id)
    
    def search_similar(self, document_id: int, query: str, k: int = 4) -> List[Dict]:
        """
        Search for similar chunks in a document's vector store
        
        Args:
            document_id: ID of the document
            query: Search query
            k: Number of results to return
            
        Returns:
            List of similar chunks with metadata and scores
        """
        if document_id not in self.vector_stores:
            # Try to load from disk
            if not self._load_vector_store(document_id):
                raise Exception(f"Vector store for document {document_id} not found")
        
        store = self.vector_stores[document_id]
        index = store["index"]
        chunks = store["chunks"]
        
        # Get query embedding
        query_embedding = self._get_embeddings([query])[0]
        query_array = np.array([query_embedding]).astype('float32')
        
        # Search in FAISS index
        distances, indices = index.search(query_array, k)
        
        # Prepare results with metadata
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(chunks):
                chunk = chunks[idx]
                results.append({
                    "text": chunk["text"],
                    "page": chunk.get("page", 1),
                    "score": float(distances[0][i]),
                    "chunk_id": chunk["chunk_id"]
                })
        
        return results
    
    def delete_vector_store(self, document_id: int):
        """Delete a vector store from memory and disk"""
        # Remove from memory
        if document_id in self.vector_stores:
            del self.vector_stores[document_id]
        
        # Remove from disk
        store_file = self.store_path / f"store_{document_id}.pkl"
        if store_file.exists():
            store_file.unlink()
    
    def load_all_stores(self):
        """Load all persisted vector stores into memory"""
        for store_file in self.store_path.glob("store_*.pkl"):
            try:
                document_id = int(store_file.stem.split('_')[1])
                self._load_vector_store(document_id)
            except Exception as e:
                print(f"Error loading store {store_file}: {e}")
    
    def _get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI API"""
        try:
            response = self.openai_client.embeddings.create(
                input=texts,
                model=settings.EMBEDDING_MODEL
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            raise Exception(f"Error generating embeddings: {str(e)}")
    
    def _save_vector_store(self, document_id: int):
        """Persist vector store to disk"""
        if document_id not in self.vector_stores:
            return
        
        store = self.vector_stores[document_id]
        store_file = self.store_path / f"store_{document_id}.pkl"
        
        # Serialize FAISS index
        index_bytes = faiss.serialize_index(store["index"])
        
        # Save everything
        with open(store_file, 'wb') as f:
            pickle.dump({
                "index_bytes": index_bytes,
                "chunks": store["chunks"],
                "filename": store["filename"]
            }, f)
    
    def _load_vector_store(self, document_id: int) -> bool:
        """Load vector store from disk"""
        store_file = self.store_path / f"store_{document_id}.pkl"
        
        if not store_file.exists():
            return False
        
        try:
            with open(store_file, 'rb') as f:
                data = pickle.load(f)
            
            # Deserialize FAISS index
            index = faiss.deserialize_index(data["index_bytes"])
            
            # Load into memory
            self.vector_stores[document_id] = {
                "index": index,
                "chunks": data["chunks"],
                "filename": data["filename"]
            }
            
            return True
        except Exception as e:
            print(f"Error loading vector store {document_id}: {e}")
            return False

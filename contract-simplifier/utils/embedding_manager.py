import os
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

class EmbeddingManager:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.text_chunks = []
        
    def create_embeddings(self, chunks):
        """
        Create embeddings for text chunks
        """
        self.text_chunks = chunks
        embeddings = self.model.encode(chunks, show_progress_bar=True)
        return embeddings
    
    def build_faiss_index(self, embeddings):
        """
        Build FAISS index from embeddings
        """
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings.astype(np.float32))
        return self.index
    
    def save_index(self, path):
        """
        Save FAISS index to file
        """
        if self.index is not None:
            faiss.write_index(self.index, path)
    
    def load_index(self, path):
        """
        Load FAISS index from file
        """
        self.index = faiss.read_index(path)
        return self.index
    
    def search_similar(self, query, k=5):
        """
        Search for similar chunks to query
        """
        if self.index is None:
            raise ValueError("Index not built or loaded")
        
        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(query_embedding.astype(np.float32), k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.text_chunks):
                results.append({
                    'chunk': self.text_chunks[idx],
                    'distance': distances[0][i]
                })
        
        return results
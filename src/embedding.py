import numpy as np
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Any
# from src.data_loader import load_all_documents

class EmbeddingPipeline:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2', chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.model = SentenceTransformer(model_name)
        print(f"[DEBUG] Loaded embedding model: {model_name} with dimension {self.model.get_sentence_embedding_dimension()}")
        
    def chunk_documents(self, documents: List[Any]) -> List[Any]:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ".", "?", "!", " ", ""]
        )
        
        chunked_docs = text_splitter.split_documents(documents)
        print(f"[INFO] Split {len(documents)} documents into {len(chunked_docs)} chunks.")
        return chunked_docs
    
    def embed_documents(self, chunks: List[Any]) -> np.ndarray:
        texts = [chunk.page_content for chunk in chunks]
        print(f"[DEBUG] Generating embeddings for {len(texts)} chunks...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        print(f"[DEBUG] Generated embeddings with shape: {embeddings.shape}")
        return embeddings
 
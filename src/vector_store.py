import uuid
import chromadb
import os
from typing import List, Any
import numpy as np
from sentence_transformers import SentenceTransformer

class VectorStore:
    "Manages document embeddings in a ChromaDB vector store"
    
    def __init__(self, collection_name: str = "s3_pricing", model_name: str = 'all-MiniLM-L6-v2',persist_directory: str = "./data/vector_store"):
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.model = SentenceTransformer(model_name)
        self.client = None
        self.collection = None
        self._initialize_store()
    
    def _initialize_store(self):
        try:
            # Create persistent ChromaDB client
            os.makedirs(self.persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(path=self.persist_directory)
            
            # Get or Create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Document Embeddings for S3 Pricing"}
            )
            print(f"[DEBUG] Vector store initialized with collection: {self.collection_name}")
            print(f"[INFO] Existing documents in collection: {self.collection.count()}")
        except Exception as e:
            print(f"[ERROR] Error initializing vector store: {e}")
            raise
        
    def add_documents(self, documents: List[Any], embeddings: np.ndarray):
        if len(documents) != len(embeddings):
            raise ValueError("[ERROR] Number of documents and embeddings must match.")
        
        print(f"[DEBUG] Adding {len(documents)} documents to the vector store ...")
        
        # Prepare data for chromaDB
        ids = []
        metadatas = []
        document_text = []
        embeddings_list = []
        
        for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
            # Generate a unique ID for each document
            doc_id = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(doc_id)
            # Prepare metadata
            metadata = dict(doc.metadata)
            source_path = metadata['source']
            metadata['file_name'] = os.path.basename(str(source_path))
            metadata['chunk_index'] = i
            metadata['content_length'] = len(doc.page_content)
            metadatas.append(metadata)
            # Document Content
            document_text.append(doc.page_content)
            # Embedding
            embeddings_list.append(embedding.tolist())
        
        # Add to ChromaDB collection
        try:
            self.collection.add(
                ids=ids,
                metadatas=metadatas,
                documents=document_text,
                embeddings=embeddings_list
            )
            print(f"[INFO] Successfully added {len(documents)} documents to the vector store.")
            print(f"[INFO] Total documents in collection: {self.collection.count()}")
        
        except Exception as e:
            print(f"[ERROR] Error adding documents to vector store: {e}")
            raise

    def clear_collection(self):
        try:
            self.client.delete_collection(self.collection_name)
            print(f"[INFO] Collection '{self.collection_name}' cleared.")
            # Re-initialize the collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Document Embeddings for S3 Pricing"}
            )
        except Exception as e:
            print(f"[ERROR] Error clearing collection: {e}")
            raise
    
    def retrieve(self, query: str, top_k: int = 25, score_threshold: float = 0.0 ) -> List[Any]:
        print(f"[DEBUG] Top K: {top_k}, Score threshold: {score_threshold}")
        
        query_embedding = self.model.encode([query], show_progress_bar=True)[0]
        
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k
            )
            # print("[DEBUG] Retrieval results:", results.keys())
            retrieved_docs = []
            print('[DEBUG] Results distances:', results['distances'])
            
            if results['documents'] and results['documents'][0]:
                documents, metadatas, distances, ids = (results[k][0] for k in ['documents', 'metadatas', 'distances', 'ids'])
                
                for i, (doc_id, document, metadata, distance) in enumerate(zip(ids, documents, metadatas, distances)):
                    similarity_score = 1 - distance
                    
                    if similarity_score >= score_threshold:
                        retrieved_docs.append({
                            'id': doc_id,
                            'content': document,
                            'metadata': metadata,
                            'similarity_score': similarity_score,
                            'distance': distance,
                            'rank': i + 1
                        })
                
                print(f"[INFO] Retrieved {len(retrieved_docs)} documents (after filtering)")
            else:
                print("[INFO] No documents found")
            
            return retrieved_docs
            
        except Exception as e:
            print(f"[ERROR] Error during retrieval: {e}")
            return []
    
    
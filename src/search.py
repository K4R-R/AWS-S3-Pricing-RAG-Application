# Simple RAG pipeline with groq LLM
from langchain_groq import ChatGroq
from dotenv import load_dotenv, find_dotenv
from typing import Dict, Any
import os
from src.rerankers.late_interaction import rerank_with_late_interaction
# from src.rerankers.cross_encoder import rerank_with_cross_encoder

load_dotenv(find_dotenv(), override=True)

class AdvancedRAGPipeline:
    def __init__(self, retrieve):
        self.retrieve = retrieve
        self.llm = ChatGroq(groq_api_key = os.getenv("GROQ_API_KEY"), model="llama-3.1-8b-instant", temperature=0.2, max_tokens=1024)
        self.history = []  # Store query history

    def query(self, question: str, top_k: int = 10, min_score: float = 0.0, summarize: bool = True) -> Dict[str, Any]:
        # Retrieve relevant documents
        retrieved_docs = self.retrieve(question, top_k=top_k, score_threshold=min_score)
        docs_after_rerank = rerank_with_late_interaction(question, retrieved_docs)
        print('[DEBUG] Ranks before Reranking:', [doc['rank'] for doc in docs_after_rerank])
        
        if not docs_after_rerank:
            answer = "No relevant context found."
            sources = []
            context = ""
        else:
            context_chunks = docs_after_rerank[:5]
            context = "\n\n".join([doc['content'] for doc in context_chunks])
            sources = [{
                'source': doc['metadata'].get('file_name', 'unknown'),
                'chunk_index': doc['metadata'].get('chunk_index', 'unknown'),
                'score': doc['similarity_score'],
                'preview': doc['content'][:120] + '...'
            } for doc in context_chunks]
            
            prompt = f"""
                Use the following context to answer the question. If the given context does not help, start with "There was no relevant information in the provided context" and answer according to your knowledge about the question.
                
                Context:
                {context}
                
                Question: 
                {question}
                
                Answer:
                """
            response = self.llm.invoke([prompt.format(context=context, question=question)])
            answer = response.content

        # Add citations to answer
        citations = [f"[{i+1}] {src['source']} (chunk {src['chunk_index']})" for i, src in enumerate(sources)]
        answer_with_citations = answer + "\n\nCitations:\n" + "\n".join(citations) if citations else answer

        # Optionally summarize answer
        summary = None
        if summarize and answer:
            summary_prompt = f"Summarize the following answer in 1 sentence:\n{answer}"
            summary_resp = self.llm.invoke([summary_prompt])
            summary = summary_resp.content

        # Store query history
        self.history.append({
            'question': question,
            'answer': answer,
            'sources': sources,
            'summary': summary
        })

        return {
            'question': question,
            'answer': answer_with_citations,
            'sources': sources,
            'summary': summary,
            'history': self.history
        }
    
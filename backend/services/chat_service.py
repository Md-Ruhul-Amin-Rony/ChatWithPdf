from typing import List, Dict, AsyncGenerator
import openai
from config import settings
from services.vector_service import VectorStoreService

class ChatService:
    def __init__(self, vector_service: VectorStoreService):
        self.vector_service = vector_service
        self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    
    def get_answer(self, document_id: int, question: str) -> Dict:
        """
        Get answer to a question using RAG (non-streaming)
        
        Args:
            document_id: ID of the document to query
            question: User's question
            
        Returns:
            Dictionary with answer and citations
        """
        # Retrieve relevant context
        similar_chunks = self.vector_service.search_similar(document_id, question, k=4)
        
        # Build context from retrieved chunks
        context = self._build_context(similar_chunks)
        
        # Generate prompt
        prompt = self._build_prompt(context, question)
        
        # Get response from LLM
        response = self.openai_client.chat.completions.create(
            model=settings.MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided document context. Always base your answers on the context provided."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=settings.MAX_TOKENS,
            temperature=settings.TEMPERATURE
        )
        
        answer = response.choices[0].message.content
        
        # Prepare citations
        citations = [
            {
                "text": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                "page": chunk["page"],
                "score": chunk["score"]
            }
            for chunk in similar_chunks
        ]
        
        return {
            "answer": answer,
            "citations": citations,
            "document_id": document_id
        }
    
    async def stream_answer(self, document_id: int, question: str) -> AsyncGenerator[str, None]:
        """
        Get answer to a question using RAG (streaming)
        
        Args:
            document_id: ID of the document to query
            question: User's question
            
        Yields:
            Chunks of the answer as they are generated
        """
        # Retrieve relevant context
        similar_chunks = self.vector_service.search_similar(document_id, question, k=4)
        
        # Build context from retrieved chunks
        context = self._build_context(similar_chunks)
        
        # Generate prompt
        prompt = self._build_prompt(context, question)
        
        # Stream response from LLM
        stream = self.openai_client.chat.completions.create(
            model=settings.MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided document context. Always base your answers on the context provided."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=settings.MAX_TOKENS,
            temperature=settings.TEMPERATURE,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content
        
        # Send citations at the end
        citations = [
            {
                "text": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                "page": chunk["page"],
                "score": chunk["score"]
            }
            for chunk in similar_chunks
        ]
        
        yield {"citations": citations}
    
    def _build_context(self, chunks: List[Dict]) -> str:
        """Build context string from retrieved chunks"""
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            page_info = f" (Page {chunk['page']})" if chunk.get('page') else ""
            context_parts.append(f"[Context {i}]{page_info}:\n{chunk['text']}\n")
        
        return "\n".join(context_parts)
    
    def _build_prompt(self, context: str, question: str) -> str:
        """Build the prompt for the LLM"""
        return f"""Based on the following context from the document, please answer the question.

Context:
{context}

Question: {question}

Instructions:
- Answer the question based only on the provided context
- If the context doesn't contain enough information to answer the question, say so
- Be concise and accurate
- Reference specific parts of the context when relevant

Answer:"""

from openai import AsyncOpenAI
from typing import List, Dict
from app.core.config import settings
from app.core.logging import log
from tenacity import retry, stop_after_attempt, wait_exponential


class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.embedding_model = settings.OPENAI_EMBEDDING_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.temperature = settings.OPENAI_TEMPERATURE
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_embedding(self, text: str) -> List[float]:
        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            log.error(f"Error creating embedding: {e}")
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            log.error(f"Error creating batch embeddings: {e}")
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_answer(
        self,
        question: str,
        context: str,
        chat_history: List[Dict[str, str]] = None
    ) -> str:
        try:
            messages = []
            
            system_message = """You are a helpful AI assistant that answers questions based on the provided context. 
Follow these rules:
1. Only answer based on the information in the context provided
2. If the context doesn't contain enough information to answer the question, say so
3. Be concise and accurate
4. Cite specific parts of the context when relevant
5. If asked about something not in the context, politely indicate that you don't have that information"""
            
            messages.append({"role": "system", "content": system_message})
            
            if chat_history:
                for msg in chat_history[-5:]:
                    messages.append(msg)
            
            user_message = f"""Context:
{context}

Question: {question}

Please provide a detailed answer based on the context above."""
            
            messages.append({"role": "user", "content": user_message})
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            return response.choices[0].message.content
        except Exception as e:
            log.error(f"Error generating answer: {e}")
            raise
    
    async def generate_conversation_title(self, first_question: str) -> str:
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Generate a short, concise title (max 6 words) for a conversation that starts with the following question. Only return the title, nothing else."
                    },
                    {"role": "user", "content": first_question}
                ],
                max_tokens=20,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            log.error(f"Error generating title: {e}")
            return "New Conversation"


llm_service = LLMService()

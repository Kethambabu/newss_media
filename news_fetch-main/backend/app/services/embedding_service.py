"""
Embedding Service
Generates text embeddings for vector search using Groq
"""

from typing import List, Optional
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("embedding")


class EmbeddingService:
    """Service for generating text embeddings"""
    
    def __init__(self):
        """Initialize embedding service"""
        self.dimension = settings.pinecone_dimension
        self.groq_client = None
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize embedding service
        
        Returns:
            bool: True if successful
        """
        try:
            from app.services.groq_client import groq_client
            
            if not groq_client._initialized:
                logger.warning("Groq client not initialized, embedding service will use fallback")
                self._initialized = True
                return True
            
            self.groq_client = groq_client
            self._initialized = True
            logger.info("✅ Embedding service initialized with Groq")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize embedding service: {e}")
            self._initialized = True  # Still allow service to work with fallback
            return True
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector from text
        
        Args:
            text: Input text to embed
        
        Returns:
            Embedding vector (list of floats) or None if failed
        """
        if not self._initialized:
            logger.error("Embedding service not initialized")
            return None
        
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return None
        
        # Try Groq if available
        if self.groq_client and self.groq_client._initialized:
            try:
                embedding = self.groq_client.generate_embedding(text)
                if embedding:
                    logger.debug(f"Generated embedding for text: {text[:50]}...")
                    return embedding
            except Exception as e:
                logger.warning(f"Groq embedding failed, using fallback: {e}")
        
        # Fallback: hash-based embedding (deterministic)
        return self._generate_fallback_embedding(text)
    
    def _generate_fallback_embedding(self, text: str) -> List[float]:
        """
        Generate fallback embedding using hash-based method
        This is deterministic and works without API calls
        
        Args:
            text: Input text
        
        Returns:
            Embedding vector
        """
        import hashlib
        import struct
        
        # Create hash from text
        text_hash = hashlib.sha256(text.encode('utf-8')).digest()
        
        # Generate multiple hashes for longer vectors
        embeddings = []
        for i in range(self.dimension):
            # Create hash for each dimension
            hash_input = f"{text}{i}".encode('utf-8')
            hash_val = hashlib.sha256(hash_input).digest()
            
            # Convert to float and normalize
            val = struct.unpack('>I', hash_val[:4])[0]
            normalized = (val / 4294967295.0) * 2 - 1  # Normalize to [-1, 1]
            embeddings.append(normalized)
        
        logger.debug("Generated fallback embedding")
        return embeddings
    
    def generate_article_embedding(
        self,
        title: str,
        content: str,
        summary: Optional[str] = None
    ) -> Optional[List[float]]:
        """
        Generate embedding for article (title + content)
        
        Args:
            title: Article title
            content: Article content
            summary: Optional summary
        
        Returns:
            Embedding vector
        """
        if not title and not content:
            logger.warning("Empty article provided for embedding")
            return None
        
        # Combine title and content for embedding
        # Prioritize title for better semantic matching
        if summary:
            combined_text = f"{title}\n\n{summary}\n\n{content[:2000]}"  # Limit content length
        else:
            combined_text = f"{title}\n\n{content[:2000]}"
        
        return self.generate_embedding(combined_text)
    
    def generate_batch_embeddings(self, texts: List[str]) -> List[Optional[List[float]]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
        
        Returns:
            List of embedding vectors
        """
        embeddings = []
        for text in texts:
            embedding = self.generate_embedding(text)
            embeddings.append(embedding)
        
        return embeddings


# Global embedding service instance
embedding_service = EmbeddingService()


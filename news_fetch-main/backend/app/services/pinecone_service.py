"""
Pinecone Vector Database Service
Handles Pinecone connection, index management, and vector operations
"""

from pinecone import Pinecone, ServerlessSpec
from typing import List, Dict, Optional, Any
from app.config import settings
from app.utils.logger import get_logger
import time

logger = get_logger("pinecone")


class PineconeService:
    """Pinecone vector database service"""
    
    def __init__(self):
        """Initialize Pinecone service"""
        self.api_key = settings.pinecone_api_key
        self.index_name = settings.pinecone_index_name
        self.dimension = settings.pinecone_dimension
        self.environment = settings.pinecone_environment
        
        # Namespaces
        self.NAMESPACE_ARTICLES = "articles"
        self.NAMESPACE_VERIFICATIONS = "verifications"
        
        self.pc: Optional[Pinecone] = None
        self.index = None
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize Pinecone connection and index
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            if not self.api_key:
                logger.error("Pinecone API key not found in environment variables")
                logger.error("Please set PINECONE_API_KEY in your .env file")
                return False
            
            logger.info("Initializing Pinecone connection...")
            logger.info(f"Index name: {self.index_name}")
            logger.info(f"Dimension: {self.dimension}")
            logger.info(f"Environment: {self.environment}")
            
            # Initialize Pinecone client
            self.pc = Pinecone(api_key=self.api_key)
            
            # Check if index exists, create if not
            existing_indexes = [idx.name for idx in self.pc.list_indexes()]
            
            if self.index_name not in existing_indexes:
                logger.info(f"Index '{self.index_name}' does not exist. Creating...")
                self._create_index()
            else:
                logger.info(f"Index '{self.index_name}' already exists")
            
            # Connect to index
            self.index = self.pc.Index(self.index_name)
            
            # Wait for index to be ready
            self._wait_for_index_ready()
            
            # Verify connection
            stats = self.index.describe_index_stats()
            logger.info(f"Pinecone index stats: {stats}")
            
            self._initialized = True
            logger.info("Pinecone initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
            logger.error("Make sure:")
            logger.error("1. PINECONE_API_KEY is set in .env file")
            logger.error("2. You have a Pinecone account (https://www.pinecone.io/)")
            logger.error("3. Your API key is valid")
            return False
    
    def _create_index(self):
        """Create Pinecone index with serverless configuration"""
        try:
            logger.info(f"Creating index '{self.index_name}' with dimension {self.dimension}...")
            
            self.pc.create_index(
                name=self.index_name,
                dimension=self.dimension,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=self.environment
                )
            )
            
            logger.info(f"Index '{self.index_name}' created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create index: {e}")
            raise
    
    def _wait_for_index_ready(self, max_wait: int = 60):
        """Wait for index to be ready"""
        logger.info("Waiting for index to be ready...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                stats = self.index.describe_index_stats()
                if stats.get("total_vector_count") is not None:
                    logger.info("Index is ready")
                    return
            except Exception:
                pass
            
            time.sleep(2)
        
        logger.warning("Index readiness check timed out, but continuing...")
    
    def upsert_article(
        self,
        article_id: str,
        vector: List[float],
        metadata: Dict[str, Any],
        namespace: str = None
    ) -> bool:
        """
        Upsert article embedding to Pinecone
        
        Args:
            article_id: Unique article identifier
            vector: Embedding vector (list of floats)
            metadata: Article metadata (title, source, category, etc.)
            namespace: Namespace to use (default: articles)
        
        Returns:
            bool: True if successful
        """
        if not self._initialized:
            logger.error("Pinecone not initialized")
            return False
        
        try:
            namespace = namespace or self.NAMESPACE_ARTICLES
            
            # Prepare vector data
            vector_data = {
                "id": article_id,
                "values": vector,
                "metadata": metadata
            }
            
            # Upsert to Pinecone
            self.index.upsert(vectors=[vector_data], namespace=namespace)
            
            logger.debug(f"Upserted article {article_id} to namespace '{namespace}'")
            return True
            
        except Exception as e:
            logger.error(f"Failed to upsert article {article_id}: {e}")
            return False
    
    def search_similar_articles(
        self,
        query_vector: List[float],
        top_k: int = 5,
        min_score: float = 0.7,
        namespace: str = None,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar articles using vector similarity
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            min_score: Minimum similarity score (0-1)
            namespace: Namespace to search (default: articles)
            filter: Metadata filter (e.g., {"category": "Technology"})
        
        Returns:
            List of similar articles with scores and metadata
        """
        if not self._initialized:
            logger.error("Pinecone not initialized")
            return []
        
        try:
            namespace = namespace or self.NAMESPACE_ARTICLES
            
            # Perform similarity search
            results = self.index.query(
                vector=query_vector,
                top_k=top_k,
                include_metadata=True,
                namespace=namespace,
                filter=filter
            )
            
            # Process results
            similar_articles = []
            for match in results.get("matches", []):
                if match.get("score", 0) >= min_score:
                    similar_articles.append({
                        "id": match.get("id"),
                        "score": match.get("score"),
                        "metadata": match.get("metadata", {})
                    })
            
            logger.debug(f"Found {len(similar_articles)} similar articles")
            return similar_articles
            
        except Exception as e:
            logger.error(f"Failed to search similar articles: {e}")
            return []
    
    def upsert_verification(
        self,
        verification_id: str,
        vector: List[float],
        metadata: Dict[str, Any]
    ) -> bool:
        """
        Upsert verification query embedding to Pinecone
        
        Args:
            verification_id: Unique verification identifier
            vector: Embedding vector
            metadata: Verification metadata
        
        Returns:
            bool: True if successful
        """
        if not self._initialized:
            logger.error("Pinecone not initialized")
            return False
        
        try:
            vector_data = {
                "id": verification_id,
                "values": vector,
                "metadata": metadata
            }
            
            self.index.upsert(
                vectors=[vector_data],
                namespace=self.NAMESPACE_VERIFICATIONS
            )
            
            logger.debug(f"Upserted verification {verification_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to upsert verification {verification_id}: {e}")
            return False
    
    def search_for_verification(
        self,
        query_vector: List[float],
        top_k: int = 5,
        min_score: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Search articles namespace for verification cross-reference
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results
            min_score: Minimum similarity score
        
        Returns:
            List of similar articles for cross-reference
        """
        return self.search_similar_articles(
            query_vector=query_vector,
            top_k=top_k,
            min_score=min_score,
            namespace=self.NAMESPACE_ARTICLES
        )
    
    def delete_article(self, article_id: str, namespace: str = None) -> bool:
        """
        Delete article from Pinecone
        
        Args:
            article_id: Article identifier
            namespace: Namespace to delete from
        
        Returns:
            bool: True if successful
        """
        if not self._initialized:
            logger.error("Pinecone not initialized")
            return False
        
        try:
            namespace = namespace or self.NAMESPACE_ARTICLES
            self.index.delete(ids=[article_id], namespace=namespace)
            logger.debug(f"Deleted article {article_id} from namespace '{namespace}'")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete article {article_id}: {e}")
            return False
    
    def get_index_stats(self) -> Dict[str, Any]:
        """
        Get index statistics
        
        Returns:
            Dictionary with index statistics
        """
        if not self._initialized:
            return {}
        
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vector_count": stats.get("total_vector_count", 0),
                "namespaces": stats.get("namespaces", {}),
                "dimension": stats.get("dimension", 0)
            }
        except Exception as e:
            logger.error(f"Failed to get index stats: {e}")
            return {}
    
    def check_duplicate(
        self,
        query_vector: List[float],
        threshold: float = 0.95,
        namespace: str = None
    ) -> Optional[Dict[str, Any]]:
        """
        Check if article is duplicate based on similarity
        
        Args:
            query_vector: Article embedding vector
            threshold: Similarity threshold for duplicate detection
            namespace: Namespace to check
        
        Returns:
            Duplicate article if found, None otherwise
        """
        similar = self.search_similar_articles(
            query_vector=query_vector,
            top_k=1,
            min_score=threshold,
            namespace=namespace
        )
        
        if similar:
            logger.info(f"Duplicate detected with score: {similar[0]['score']}")
            return similar[0]
        
        return None
    
    def close(self):
        """Close Pinecone connection"""
        if self.pc:
            # Pinecone client doesn't need explicit closing in newer versions
            logger.info("Pinecone connection closed")
            self._initialized = False


# Global Pinecone service instance
pinecone_service = PineconeService()


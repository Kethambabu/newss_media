"""
OpenRouter API Client
Handles communication with OpenRouter API for LLM access (Gemini, Llama)
"""

import time
import httpx
from typing import Optional, Dict, Any, List
from app.config import settings
from app.utils.logger import get_logger
from datetime import datetime, timedelta

logger = get_logger("openrouter")


class RateLimiter:
    """Simple rate limiter for API calls"""
    
    def __init__(self, max_calls: int = 60, time_window: int = 60):
        """
        Initialize rate limiter
        
        Args:
            max_calls: Maximum number of calls allowed
            time_window: Time window in seconds
        """
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = []
    
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = datetime.now()
        
        # Remove calls outside time window
        self.calls = [call_time for call_time in self.calls 
                     if now - call_time < timedelta(seconds=self.time_window)]
        
        # If at limit, wait
        if len(self.calls) >= self.max_calls:
            oldest_call = self.calls[0]
            wait_time = self.time_window - (now - oldest_call).total_seconds()
            if wait_time > 0:
                logger.debug(f"Rate limit reached, waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                # Clean up again after waiting
                self.calls = [call_time for call_time in self.calls 
                             if datetime.now() - call_time < timedelta(seconds=self.time_window)]
        
        # Record this call
        self.calls.append(datetime.now())


class OpenRouterClient:
    """OpenRouter API client with retry logic and rate limiting"""
    
    def __init__(self):
        """Initialize OpenRouter client"""
        self.api_key = settings.openrouter_api_key
        self.base_url = settings.openrouter_base_url
        self.gemini_pro_model = settings.gemini_pro_model
        self.gemini_pro_15_model = settings.gemini_pro_15_model
        self.llama_model = settings.llama_model
        
        # Rate limiter: 60 calls per minute
        self.rate_limiter = RateLimiter(max_calls=60, time_window=60)
        
        # HTTP client
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=30.0,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://github.com/news-media-platform",
                "X-Title": "News Media Intelligence Platform"
            }
        )
        
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize OpenRouter client
        
        Returns:
            bool: True if successful
        """
        try:
            if not self.api_key:
                logger.error("OpenRouter API key not found in environment variables")
                logger.error("Please set OPENROUTER_API_KEY in your .env file")
                return False
            
            logger.info("Initializing OpenRouter client...")
            logger.info(f"Base URL: {self.base_url}")
            logger.info(f"Gemini Pro: {self.gemini_pro_model}")
            logger.info(f"Gemini Pro 1.5: {self.gemini_pro_15_model}")
            logger.info(f"Llama 3: {self.llama_model}")
            
            # Test connection
            if self._test_connection():
                self._initialized = True
                logger.info("✅ OpenRouter client initialized successfully")
                return True
            else:
                logger.error("Failed to connect to OpenRouter API")
                return False
                
        except Exception as e:
            logger.error(f"Failed to initialize OpenRouter client: {e}")
            return False
    
    def _test_connection(self) -> bool:
        """Test API connection with a simple request"""
        try:
            # Simple test request
            response = self.client.get("/models")
            if response.status_code == 200:
                logger.info("OpenRouter API connection successful")
                return True
            else:
                logger.error(f"OpenRouter API returned status {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"OpenRouter connection test failed: {e}")
            return False
    
    def _make_request(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        max_retries: int = 3
    ) -> Optional[Dict[str, Any]]:
        """
        Make API request with retry logic
        
        Args:
            model: Model identifier
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            max_retries: Maximum retry attempts
        
        Returns:
            API response dict or None if failed
        """
        if not self._initialized:
            logger.error("OpenRouter client not initialized")
            return None
        
        # Rate limiting
        self.rate_limiter.wait_if_needed()
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        # Retry logic
        for attempt in range(max_retries):
            try:
                response = self.client.post(
                    "/chat/completions",
                    json=payload
                )
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 429:
                    # Rate limited - wait longer
                    wait_time = (attempt + 1) * 2
                    logger.warning(f"Rate limited, waiting {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue
                else:
                    logger.error(f"API error: {response.status_code} - {response.text}")
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    return None
                    
            except httpx.TimeoutException:
                logger.warning(f"Request timeout (attempt {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return None
            except Exception as e:
                logger.error(f"Request failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return None
        
        return None
    
    def generate_text(
        self,
        prompt: str,
        model: str = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        use_fallback: bool = True
    ) -> Optional[str]:
        """
        Generate text using LLM
        
        Args:
            prompt: Input prompt
            model: Model to use (default: Gemini Pro)
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            use_fallback: Use fallback model if primary fails
        
        Returns:
            Generated text or None if failed
        """
        model = model or self.gemini_pro_model
        
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        response = self._make_request(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        if response and "choices" in response and len(response["choices"]) > 0:
            return response["choices"][0]["message"]["content"]
        
        # Try fallback if enabled and primary failed
        if use_fallback and model != self.llama_model:
            logger.warning(f"Primary model {model} failed, trying fallback {self.llama_model}")
            return self.generate_text(
                prompt=prompt,
                model=self.llama_model,
                temperature=temperature,
                max_tokens=max_tokens,
                use_fallback=False  # Don't retry again
            )
        
        return None
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector from text using Gemini
        
        Args:
            text: Input text
        
        Returns:
            Embedding vector (768 dimensions) or None if failed
        """
        # Use Gemini Pro 1.5 for embeddings (better quality)
        # Note: OpenRouter doesn't have direct embedding endpoint for Gemini
        # We'll use a workaround: ask Gemini to generate a structured representation
        # For now, we'll use a text-to-embedding approach
        
        prompt = f"""Convert the following text into a numerical representation suitable for semantic search.
Text: {text}

Provide a structured analysis that can be converted to a 768-dimensional vector.
Focus on key concepts, entities, and semantic meaning."""

        response = self.generate_text(
            prompt=prompt,
            model=self.gemini_pro_15_model,
            temperature=0.3,
            max_tokens=500
        )
        
        if not response:
            return None
        
        # For Phase 1.4, we'll use a simple hash-based embedding
        # In production, you'd use a proper embedding model
        # This is a placeholder until we integrate proper embedding API
        logger.warning("Using placeholder embedding generation. Proper embedding API integration needed.")
        
        # Generate deterministic embedding from text hash
        import hashlib
        import struct
        
        # Create hash from text
        text_hash = hashlib.sha256(text.encode()).digest()
        
        # Convert to 768 floats
        embedding = []
        for i in range(0, 768 * 4, 4):  # 4 bytes per float
            if i + 4 <= len(text_hash):
                val = struct.unpack('>I', text_hash[i:i+4])[0]
                # Normalize to [-1, 1]
                normalized = (val / 4294967295.0) * 2 - 1
                embedding.append(normalized)
            else:
                # Pad with hash-derived values
                pad_hash = hashlib.sha256(f"{text}{i}".encode()).digest()
                val = struct.unpack('>I', pad_hash[:4])[0]
                normalized = (val / 4294967295.0) * 2 - 1
                embedding.append(normalized)
        
        return embedding[:768]  # Ensure exactly 768 dimensions
    
    def analyze_with_model(
        self,
        prompt: str,
        model_type: str = "gemini_pro",
        temperature: float = 0.7
    ) -> Optional[str]:
        """
        Analyze text with specific model type
        
        Args:
            prompt: Analysis prompt
            model_type: "gemini_pro", "gemini_pro_15", or "llama"
            temperature: Sampling temperature
        
        Returns:
            Analysis result
        """
        model_map = {
            "gemini_pro": self.gemini_pro_model,
            "gemini_pro_15": self.gemini_pro_15_model,
            "llama": self.llama_model
        }
        
        model = model_map.get(model_type, self.gemini_pro_model)
        
        return self.generate_text(
            prompt=prompt,
            model=model,
            temperature=temperature
        )
    
    def close(self):
        """Close HTTP client"""
        if self.client:
            self.client.close()
            logger.info("OpenRouter client closed")
            self._initialized = False


# Global OpenRouter client instance
openrouter_client = OpenRouterClient()


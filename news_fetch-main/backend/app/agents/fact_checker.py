"""
Fact Checker Agent (for Verification)
Comprehensive fact-checking workflow for user-submitted URLs or text
"""

import re
import json
from typing import Dict, Any, Optional, List
from urllib.parse import urlparse
from app.agents.base_agent import BaseAgent
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
from app.utils.logger import get_logger
from app.utils.helpers import generate_uuid
from app.database.models import VerdictEnum, StatusEnum

logger = get_logger("fact_checker")

# Lazy imports for services
embedding_service = None
pinecone_service = None


class FactCheckerAgent(BaseAgent):
    """Agent for comprehensive fact-checking and verification"""
    
    # Scoring weights (matching CredibilityAnalyzer for consistency)
    SOURCE_REPUTATION_MAX = 30
    CROSS_REFERENCE_MAX = 25
    AUTHOR_VERIFICATION_MAX = 15
    FACT_CONSISTENCY_MAX = 20
    LANGUAGE_ANALYSIS_MAX = 10
    TOTAL_MAX = 100
    
    def __init__(self):
        """Initialize Fact Checker Agent"""
        super().__init__(
            name="FactChecker",
            role="fact_checker",
            agent_type="analysis",
            max_retries=3
        )
        self.groq = groq_client
    
    def initialize(self) -> bool:
        """
        Initialize the agent
        
        Returns:
            bool: True if successful
        """
        if not super().initialize():
            return False
        
        logger.info("Fact Checker Agent initialized successfully")
        return True
    
    def verify(
        self,
        input_type: str,
        input_content: str
    ) -> Dict[str, Any]:
        """
        Comprehensive fact-checking workflow
        
        Args:
            input_type: "url" or "text"
            input_content: URL string or text content
        
        Returns:
            Complete verification result matching frontend schema
        """
        logger.info(f"Starting verification for {input_type}: {input_content[:50]}...")
        
        # Step 1: Extract content
        if input_type == "url":
            article_data = self._extract_content_from_url(input_content)
        else:
            article_data = {
                "title": self._extract_title_from_text(input_content),
                "content": input_content,
                "source": "User Submitted",
                "article_url": None
            }
        
        if not article_data.get("content"):
            return {
                "score": 0,
                "verdict": "fake",
                "confidence": 0,
                "factors": [],
                "sources": [],
                "summary": "Failed to extract content for verification"
            }
        
        # Step 2: Extract claims
        claims = self._extract_claims(article_data)
        
        # Step 3: Search for similar claims in database (Pinecone)
        similar_articles = self._search_similar_claims(article_data)
        
        # Step 4: Generate verification factors
        factors = self._generate_verification_factors(
            article_data, claims, similar_articles
        )
        
        # Step 5: Calculate overall score
        total_score = sum(factor.get("score", 0) for factor in factors)
        total_score = max(0, min(100, round(total_score)))
        
        # Step 6: Determine verdict
        verdict = self._determine_verdict(total_score)
        
        # Step 7: Calculate confidence
        confidence = self._calculate_confidence(factors, total_score)
        
        # Step 8: Generate summary
        summary = self._generate_summary(factors, total_score, verdict, claims)
        
        # Step 9: Prepare cross-reference sources
        sources = self._prepare_sources(similar_articles)
        
        result = {
            "score": total_score,
            "verdict": verdict,
            "confidence": confidence,
            "factors": factors,
            "sources": sources,
            "summary": summary
        }
        
        logger.info(f"Verification complete: score={total_score}, verdict={verdict}")
        return result
    
    def _extract_content_from_url(self, url: str) -> Dict[str, Any]:
        """
        Extract content from URL
        
        Args:
            url: Article URL
        
        Returns:
            Article data dictionary
        """
        try:
            # For now, use a simple approach
            # In production, you'd use libraries like newspaper3k or beautifulsoup
            
            # Extract domain as source
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.replace("www.", "")
            source = domain.split(".")[0].title() if domain else "Unknown"
            
            # Try to fetch content (simplified - in production use proper web scraping)
            # For now, return basic structure
            return {
                "title": f"Article from {source}",
                "content": f"Content from {url} - [Content extraction would happen here]",
                "source": source,
                "article_url": url,
                "author": None
            }
            
        except Exception as e:
            logger.error(f"Error extracting content from URL: {e}")
            return {
                "title": "Unknown",
                "content": "",
                "source": "Unknown",
                "article_url": url
            }
    
    def _extract_title_from_text(self, text: str) -> str:
        """Extract title from text (first sentence or first line)"""
        lines = text.strip().split("\n")
        if lines:
            first_line = lines[0].strip()
            if len(first_line) > 100:
                return first_line[:100] + "..."
            return first_line
        return "User Submitted Text"
    
    def _extract_claims(self, article_data: Dict[str, Any]) -> List[str]:
        """
        Extract claims from article using AutoGen
        
        Args:
            article_data: Article data dictionary
        
        Returns:
            List of extracted claims
        """
        logger.info("Extracting claims from article...")
        
        title = article_data.get("title", "")
        content = article_data.get("content", "")
        
        prompt = f"""Extract factual claims from the following article.

Title: {title}
Content: {content[:2000]}

Identify all factual claims (statements that can be verified as true or false).
Focus on:
- Specific facts and figures
- Claims about events
- Statements about people or organizations
- Statistical claims

Provide a numbered list of claims, one per line.

Format:
1. [claim 1]
2. [claim 2]
3. [claim 3]
..."""
        
        try:
            if not self._initialized:
                if not self.initialize():
                    return self._fallback_claim_extraction(content)
            
            response = self.process(prompt)
            
            if not response:
                return self._fallback_claim_extraction(content)
            
            # Parse claims from response
            claims = []
            lines = response.split("\n")
            for line in lines:
                # Match numbered list items
                match = re.search(r'^\d+\.\s*(.+)$', line.strip())
                if match:
                    claim = match.group(1).strip()
                    if claim:
                        claims.append(claim)
            
            if not claims:
                return self._fallback_claim_extraction(content)
            
            logger.info(f"Extracted {len(claims)} claims")
            return claims[:10]  # Limit to 10 claims
            
        except Exception as e:
            logger.error(f"Error extracting claims: {e}")
            return self._fallback_claim_extraction(content)
    
    def _fallback_claim_extraction(self, content: str) -> List[str]:
        """Fallback claim extraction using simple heuristics"""
        # Extract sentences that look like claims
        sentences = re.split(r'[.!?]+', content)
        claims = []
        
        claim_indicators = ["is", "are", "was", "were", "has", "have", "will", "did", "does"]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and any(indicator in sentence.lower() for indicator in claim_indicators):
                claims.append(sentence)
                if len(claims) >= 5:
                    break
        
        return claims
    
    def _search_similar_claims(
        self,
        article_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Search for similar claims using:
        1. Pinecone (internal database)
        2. MySQL database (fallback)
        3. News API (external fresh news) - NEW FEATURE
        
        Args:
            article_data: Article data dictionary
        
        Returns:
            List of similar articles from all sources
        """
        logger.info("Searching for similar claims...")
        
        all_similar_articles = []
        
        # Step 1: Search Pinecone (internal database)
        pinecone_articles = self._search_in_pinecone(article_data)
        if pinecone_articles:
            all_similar_articles.extend(pinecone_articles)
            logger.info(f"Found {len(pinecone_articles)} similar articles in Pinecone")
        
        # Step 2: Search News API for fresh news (NEW - for recent claims verification)
        try:
            news_api_articles = self._search_news_api(article_data)
            if news_api_articles:
                all_similar_articles.extend(news_api_articles)
                logger.info(f"Found {len(news_api_articles)} articles from News API")
        except Exception as e:
            logger.warning(f"News API search failed (non-critical): {e}")
            # Continue without News API results - don't break existing functionality
        
        # Step 3: If no results found, try MySQL database search
        if not all_similar_articles:
            logger.info("No results from Pinecone/News API, trying database search...")
            db_articles = self._search_similar_in_database(article_data)
            if db_articles:
                all_similar_articles.extend(db_articles)
                logger.info(f"Found {len(db_articles)} similar articles in database")
        
        # Remove duplicates based on title
        unique_articles = []
        seen_titles = set()
        for article in all_similar_articles:
            title = article.get("title", "").lower().strip()
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_articles.append(article)
        
        logger.info(f"Total unique similar articles found: {len(unique_articles)}")
        return unique_articles[:10]  # Return top 10 unique articles
    
    def _search_in_pinecone(
        self,
        article_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Search for similar articles in Pinecone vector database
        
        Args:
            article_data: Article data dictionary
        
        Returns:
            List of similar articles from Pinecone
        """
        # Lazy import
        global pinecone_service, embedding_service
        if pinecone_service is None:
            from app.services import pinecone_service as ps, embedding_service as es
            pinecone_service = ps
            embedding_service = es
        
        if not pinecone_service._initialized:
            return []
        
        try:
            # Generate embedding for article
            article_text = f"{article_data.get('title', '')} {article_data.get('content', '')}"
            embedding = embedding_service.generate_embedding(article_text[:1000])
            
            if not embedding:
                return []
            
            # Search in Pinecone
            results = pinecone_service.index.query(
                vector=embedding,
                top_k=5,
                namespace=pinecone_service.NAMESPACE_ARTICLES,
                include_metadata=True
            )
            
            similar_articles = []
            for match in results.matches:
                if match.score >= 0.7:  # Similarity threshold
                    similar_articles.append({
                        "id": match.id,
                        "title": match.metadata.get("title", ""),
                        "source": match.metadata.get("source", ""),
                        "url": match.metadata.get("article_url") or match.metadata.get("url", ""),
                        "similarity": match.score,
                        "from_pinecone": True
                    })
            
            return similar_articles
            
        except Exception as e:
            logger.error(f"Error searching Pinecone: {e}")
            return []
    
    def _extract_keywords(
        self,
        article_data: Dict[str, Any]
    ) -> List[str]:
        """
        Extract keywords from article for News API search
        
        Args:
            article_data: Article data dictionary
        
        Returns:
            List of keywords for searching
        """
        title = article_data.get("title", "")
        content = article_data.get("content", "")
        
        # Combine title and first part of content
        text = f"{title} {content[:500]}"
        
        # Extract important words (nouns, proper nouns, key phrases)
        # Simple keyword extraction - remove common words
        import re
        
        # Remove special characters
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # Split into words
        words = text.lower().split()
        
        # Common stop words to filter out
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that',
            'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
            'what', 'which', 'who', 'when', 'where', 'why', 'how', 'about'
        }
        
        # Filter out stop words and short words
        keywords = [
            word for word in words
            if len(word) > 3 and word not in stop_words
        ]
        
        # Get most frequent words (top keywords)
        from collections import Counter
        word_counts = Counter(keywords)
        top_keywords = [word for word, count in word_counts.most_common(5)]
        
        # Also extract potential entity names (capitalized words from title)
        title_words = title.split()
        entities = [word for word in title_words if word[0].isupper() and len(word) > 2]
        
        # Combine and deduplicate
        all_keywords = list(set(top_keywords + entities[:3]))
        
        # Limit to 3-5 keywords for News API search
        return all_keywords[:5]
    
    def _search_news_api(
        self,
        article_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Search News API for fresh articles related to the claim
        
        This allows verification of recent news claims that may not be in the database yet.
        
        Args:
            article_data: Article data dictionary
        
        Returns:
            List of articles from News API
        """
        logger.info("Searching News API for fresh articles...")
        
        try:
            # Extract keywords from the claim
            keywords = self._extract_keywords(article_data)
            
            if not keywords:
                logger.warning("No keywords extracted for News API search")
                return []
            
            # Lazy import
            from app.services.serp_api_client import serp_api_client
            from app.services.news_data_client import news_data_client
            
            all_articles = []
            
            # Search for each keyword (limit to top 3 keywords to avoid rate limits)
            for keyword in keywords[:3]:
                try:
                    # Try Serp API first
                    if serp_api_client._initialized:
                        articles = serp_api_client.search_by_query(
                            query=keyword,
                            limit=10,
                            language="en"
                        )
                        
                        if articles:
                            # Normalize Serp API articles
                            for article in articles:
                                normalized = {
                                    "id": f"serp_{article.get('url', '').split('/')[-1][:20]}",
                                    "title": article.get("title", ""),
                                    "source": article.get("source", {}).get("name", "Unknown") if isinstance(article.get("source"), dict) else str(article.get("source", "Unknown")),
                                    "url": article.get("url", ""),
                                    "similarity": 0.75,  # Default similarity for Serp API results
                                    "from_news_api": True,  # Keep this flag name for compatibility
                                    "published_at": article.get("publishedAt")
                                }
                                all_articles.append(normalized)
                    
                    # If NewsAPI didn't return results, try NewsData.io as fallback
                    if not all_articles and news_data_client._initialized:
                        articles = news_data_client.search_by_query(
                            query=keyword,
                            limit=10,
                            language="en"
                        )
                        
                        if articles:
                            # Normalize NewsData.io articles
                            for article in articles:
                                normalized = {
                                    "id": f"newsdata_{article.get('link', '').split('/')[-1][:20]}",
                                    "title": article.get("title", ""),
                                    "source": article.get("source_id", "Unknown"),
                                    "url": article.get("link", ""),
                                    "similarity": 0.75,
                                    "from_news_api": True,
                                    "published_at": article.get("pubDate")
                                }
                                all_articles.append(normalized)
                    
                    # If we found articles, break (don't search all keywords)
                    if all_articles:
                        break
                        
                except Exception as e:
                    logger.warning(f"Error searching News API for keyword '{keyword}': {e}")
                    continue
            
            # Remove duplicates based on URL
            unique_articles = []
            seen_urls = set()
            for article in all_articles:
                url = article.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    unique_articles.append(article)
            
            logger.info(f"Found {len(unique_articles)} unique articles from News API")
            return unique_articles[:10]  # Return top 10
            
        except Exception as e:
            logger.error(f"Error in News API search: {e}")
            return []  # Return empty list - don't break existing functionality
    
    def _search_similar_in_database(
        self,
        article_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Search for similar articles in MySQL database"""
        try:
            from app.database.connection import get_db
            from app.database.models import Article as ArticleModel
            
            title = article_data.get("title", "")
            if not title:
                return []
            
            with get_db() as db:
                # Select only columns we need to avoid missing column errors
                try:
                    articles = db.query(
                        ArticleModel.id,
                        ArticleModel.title,
                        ArticleModel.source,
                        ArticleModel.article_url
                    ).filter(
                        ArticleModel.title.contains(title[:50])
                    ).limit(5).all()
                    
                    similar = []
                    for article in articles:
                        similar.append({
                            "id": article.id,
                            "title": article.title,
                            "source": article.source or "",
                            "url": article.article_url or "",
                            "similarity": 0.8  # Estimated
                        })
                    
                    return similar
                except Exception as db_error:
                    # If query fails due to missing columns, try raw SQL
                    logger.warning(f"Standard query failed: {db_error}, trying alternative approach")
                    try:
                        # Use raw SQL to select only existing columns
                        from sqlalchemy import text
                        result = db.execute(
                            text("SELECT id, title, source, article_url FROM articles WHERE title LIKE :pattern LIMIT 5"),
                            {"pattern": f"%{title[:50]}%"}
                        )
                        similar = []
                        for row in result:
                            similar.append({
                                "id": row[0],
                                "title": row[1] or "",
                                "source": row[2] or "",
                                "url": row[3] or "",
                                "similarity": 0.8
                            })
                        return similar
                    except Exception as sql_error:
                        logger.error(f"Alternative query also failed: {sql_error}")
                        return []
                
        except Exception as e:
            logger.error(f"Error searching database: {e}")
            return []
    
    def _generate_verification_factors(
        self,
        article_data: Dict[str, Any],
        claims: List[str],
        similar_articles: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate all verification factors
        
        Args:
            article_data: Article data
            claims: Extracted claims
            similar_articles: Similar articles found
        
        Returns:
            List of verification factors
        """
        factors = []
        
        # 1. Source Reputation
        source_factor = self._check_source_reputation(
            article_data.get("source", ""),
            article_data.get("article_url", "")
        )
        factors.append(source_factor)
        
        # 2. Cross-Reference Check
        cross_ref_factor = self._check_cross_reference(
            article_data.get("title", ""),
            article_data.get("content", ""),
            similar_articles
        )
        factors.append(cross_ref_factor)
        
        # 3. Author Verification
        author_factor = self._check_author_verification(
            article_data.get("author", ""),
            article_data.get("source", "")
        )
        factors.append(author_factor)
        
        # 4. Fact Consistency
        fact_factor = self._check_fact_consistency(
            article_data.get("title", ""),
            article_data.get("content", ""),
            claims
        )
        factors.append(fact_factor)
        
        # 5. Emotional Language Detection
        language_factor = self._check_emotional_language(
            article_data.get("title", ""),
            article_data.get("content", "")
        )
        factors.append(language_factor)
        
        # 6. Image Analysis (if applicable)
        if article_data.get("image_url"):
            image_factor = self._check_image_analysis(article_data.get("image_url"))
            factors.append(image_factor)
        
        return factors
    
    def _check_source_reputation(
        self,
        source: str,
        url: Optional[str]
    ) -> Dict[str, Any]:
        """Check source reputation"""
        score = 0
        status = "fail"
        detail = ""
        
        # High-authority sources
        high_authority = [
            "reuters", "bbc", "cnn", "ap", "associated press",
            "the new york times", "the washington post", "the guardian",
            "bloomberg", "wall street journal", "npr"
        ]
        
        source_lower = source.lower()
        
        if any(auth in source_lower for auth in high_authority):
            score = self.SOURCE_REPUTATION_MAX
            status = "pass"
            detail = f"Source '{source}' is a well-established, credible news outlet"
        elif source and source != "Unknown":
            score = self.SOURCE_REPUTATION_MAX * 0.6
            status = "warning"
            detail = f"Source '{source}' - reputation cannot be fully verified"
        else:
            score = self.SOURCE_REPUTATION_MAX * 0.2
            status = "fail"
            detail = "Source information unavailable or unreliable"
        
        return {
            "name": "Source Reputation",
            "status": status,
            "detail": detail,
            "score": score
        }
    
    def _check_cross_reference(
        self,
        title: str,
        content: str,
        similar_articles: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Check cross-reference with other sources
        
        Now includes articles from:
        - Pinecone (internal database)
        - MySQL database
        - News API (external fresh news) - NEW
        """
        score = 0
        status = "fail"
        detail = ""
        
        if not similar_articles:
            score = self.CROSS_REFERENCE_MAX * 0.3
            status = "warning"
            detail = "No similar articles found - cannot cross-reference"
        else:
            # Count articles from different sources
            pinecone_count = sum(1 for a in similar_articles if a.get("from_pinecone", False))
            news_api_count = sum(1 for a in similar_articles if a.get("from_news_api", False))
            db_count = len(similar_articles) - pinecone_count - news_api_count
            
            total_sources = len(similar_articles)
            
            # Higher score if we have multiple sources, especially News API (fresh news)
            if total_sources >= 3:
                # Bonus if News API articles found (fresh verification)
                if news_api_count > 0:
                    score = self.CROSS_REFERENCE_MAX
                    status = "pass"
                    detail = f"Story corroborated by {total_sources} sources ({news_api_count} from fresh news, {pinecone_count + db_count} from database)"
                else:
                    score = self.CROSS_REFERENCE_MAX * 0.9
                    status = "pass"
                    detail = f"Story corroborated by {total_sources} sources from database"
            elif total_sources >= 1:
                if news_api_count > 0:
                    # News API results are valuable even if only 1-2 found
                    score = self.CROSS_REFERENCE_MAX * 0.7
                    status = "warning"
                    detail = f"Found {total_sources} similar article(s) ({news_api_count} from fresh news) - limited cross-reference"
                else:
                    score = self.CROSS_REFERENCE_MAX * 0.6
                    status = "warning"
                    detail = f"Found {total_sources} similar article(s) from database - limited cross-reference"
        
        return {
            "name": "Cross-Reference Check",
            "status": status,
            "detail": detail,
            "score": score
        }
    
    def _check_author_verification(
        self,
        author: str,
        source: str
    ) -> Dict[str, Any]:
        """Check author verification using AutoGen"""
        score = 0
        status = "warning"
        detail = ""
        
        if not author or author.strip() == "":
            score = self.AUTHOR_VERIFICATION_MAX * 0.3
            status = "warning"
            detail = "No author information available"
        else:
            # Use AutoGen to verify author
            prompt = f"""Verify the credibility of this news author.

Author: {author}
Source: {source}

Assess:
1. Is the author a known journalist or reporter?
2. Does the author have a credible track record?
3. Is the author associated with reputable news organizations?

Provide:
- Credibility assessment: [high/medium/low/unknown]
- Reasoning: [brief explanation]

Format:
Assessment: [high/medium/low/unknown]
Reasoning: [explanation]"""
            
            try:
                if not self._initialized:
                    if not self.initialize():
                        response = None
                    else:
                        response = self.process(prompt)
                else:
                    response = self.process(prompt)
                
                if response:
                    if "high" in response.lower():
                        score = self.AUTHOR_VERIFICATION_MAX * 0.9
                        status = "pass"
                        detail = f"Author '{author}': High credibility. {response[:100]}"
                    elif "medium" in response.lower():
                        score = self.AUTHOR_VERIFICATION_MAX * 0.6
                        status = "warning"
                        detail = f"Author '{author}': Medium credibility. {response[:100]}"
                    else:
                        score = self.AUTHOR_VERIFICATION_MAX * 0.4
                        status = "warning"
                        detail = f"Author '{author}': Limited verification. {response[:100]}"
                else:
                    # Fallback
                    if len(author.split()) >= 2:
                        score = self.AUTHOR_VERIFICATION_MAX * 0.6
                        status = "warning"
                        detail = f"Author '{author}' appears to be a real name but cannot verify credibility"
                    else:
                        score = self.AUTHOR_VERIFICATION_MAX * 0.4
                        status = "warning"
                        detail = f"Author '{author}' - insufficient information for verification"
                        
            except Exception as e:
                logger.warning(f"Author verification failed: {e}")
                score = self.AUTHOR_VERIFICATION_MAX * 0.5
                status = "warning"
                detail = f"Author verification unavailable: {str(e)}"
        
        return {
            "name": "Author Verification",
            "status": status,
            "detail": detail,
            "score": score
        }
    
    def _check_fact_consistency(
        self,
        title: str,
        content: str,
        claims: List[str]
    ) -> Dict[str, Any]:
        """Check fact consistency using AutoGen"""
        score = 0
        status = "warning"
        detail = ""
        
        if not claims:
            score = self.FACT_CONSISTENCY_MAX * 0.5
            status = "warning"
            detail = "Could not extract claims for fact-checking"
            return {
                "name": "Fact Consistency",
                "status": status,
                "detail": detail,
                "score": score
            }
        
        # Use fact-checking prompt
        claims_text = "\n".join([f"- {claim}" for claim in claims[:5]])
        prompt = prompt_templates.fact_checking(
            claim_text=claims_text,
            article_content=f"{title}\n\n{content[:1500]}"
        )
        
        try:
            if not self._initialized:
                if not self.initialize():
                    response = None
                else:
                    response = self.process(prompt)
            else:
                response = self.process(prompt)
            
            if response:
                # Parse response
                if "true" in response.lower() and "false" not in response.lower():
                    score = self.FACT_CONSISTENCY_MAX * 0.9
                    status = "pass"
                elif "false" in response.lower():
                    score = self.FACT_CONSISTENCY_MAX * 0.3
                    status = "fail"
                elif "mixed" in response.lower():
                    score = self.FACT_CONSISTENCY_MAX * 0.6
                    status = "warning"
                else:
                    score = self.FACT_CONSISTENCY_MAX * 0.5
                    status = "warning"
                
                # Extract confidence if available
                confidence_match = re.search(r'confidence:\s*(\d+)', response, re.IGNORECASE)
                if confidence_match:
                    confidence = int(confidence_match.group(1))
                    score = score * (confidence / 100)
                
                detail = response[:200] if len(response) > 200 else response
            else:
                score = self.FACT_CONSISTENCY_MAX * 0.5
                status = "warning"
                detail = "Could not analyze fact consistency - API error"
                
        except Exception as e:
            logger.error(f"Fact consistency check failed: {e}")
            score = self.FACT_CONSISTENCY_MAX * 0.5
            status = "warning"
            detail = f"Fact consistency analysis unavailable: {str(e)}"
        
        return {
            "name": "Fact Consistency",
            "status": status,
            "detail": detail,
            "score": score
        }
    
    def _check_emotional_language(
        self,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """Check for emotional/manipulative language"""
        score = 0
        status = "pass"
        detail = ""
        
        text = f"{title} {content}".lower()
        
        # Emotional language indicators
        emotional_words = [
            "shocking", "outrageous", "devastating", "explosive", "scandal",
            "unbelievable", "incredible", "amazing", "terrifying", "horrifying"
        ]
        
        emotional_count = sum(1 for word in emotional_words if word in text)
        
        if emotional_count >= 5:
            score = self.LANGUAGE_ANALYSIS_MAX * 0.3
            status = "fail"
            detail = f"High use of emotional language detected ({emotional_count} instances) - may indicate manipulation"
        elif emotional_count >= 2:
            score = self.LANGUAGE_ANALYSIS_MAX * 0.6
            status = "warning"
            detail = f"Moderate use of emotional language ({emotional_count} instances)"
        else:
            score = self.LANGUAGE_ANALYSIS_MAX
            status = "pass"
            detail = "Language appears objective and factual"
        
        return {
            "name": "Emotional Language Detection",
            "status": status,
            "detail": detail,
            "score": score
        }
    
    def _check_image_analysis(self, image_url: str) -> Dict[str, Any]:
        """Check image analysis (placeholder - would use image analysis API)"""
        return {
            "name": "Image Analysis",
            "status": "pass",
            "detail": "Image analysis not implemented - would check for manipulation",
            "score": self.LANGUAGE_ANALYSIS_MAX * 0.8  # Neutral score
        }
    
    def _determine_verdict(self, score: float) -> str:
        """Determine verdict based on score"""
        if score >= 70:
            return "credible"
        elif score >= 40:
            return "suspicious"
        else:
            return "fake"
    
    def _calculate_confidence(
        self,
        factors: List[Dict[str, Any]],
        score: float
    ) -> int:
        """Calculate confidence level"""
        # Base confidence on number of factors checked and score
        factor_count = len(factors)
        if factor_count >= 5:
            base_confidence = 85
        elif factor_count >= 3:
            base_confidence = 70
        else:
            base_confidence = 50
        
        # Adjust based on score
        if score >= 80:
            confidence = min(100, base_confidence + 10)
        elif score >= 60:
            confidence = base_confidence
        else:
            confidence = max(30, base_confidence - 20)
        
        return int(confidence)
    
    def _generate_summary(
        self,
        factors: List[Dict[str, Any]],
        score: float,
        verdict: str,
        claims: List[str]
    ) -> str:
        """Generate verification summary"""
        summary_parts = []
        
        summary_parts.append(
            f"This article received a verification score of {score}/100, "
            f"resulting in a '{verdict}' verdict."
        )
        
        # Add factor highlights
        pass_factors = [f for f in factors if f.get("status") == "pass"]
        warning_factors = [f for f in factors if f.get("status") == "warning"]
        fail_factors = [f for f in factors if f.get("status") == "fail"]
        
        if pass_factors:
            summary_parts.append(
                f"{len(pass_factors)} verification factor(s) passed, indicating "
                f"some credible elements."
            )
        
        if warning_factors:
            summary_parts.append(
                f"{len(warning_factors)} factor(s) raised warnings, suggesting "
                f"caution is advised."
            )
        
        if fail_factors:
            summary_parts.append(
                f"{len(fail_factors)} factor(s) failed, indicating potential "
                f"reliability issues."
            )
        
        if claims:
            summary_parts.append(
                f"Extracted {len(claims)} factual claim(s) for verification."
            )
        
        return " ".join(summary_parts)
    
    def _prepare_sources(
        self,
        similar_articles: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Prepare cross-reference sources for response
        
        Includes sources from:
        - Pinecone (internal database)
        - MySQL database
        - News API (external fresh news) - NEW
        """
        sources = []
        
        # Prioritize News API sources (fresh news) but include all sources
        # Sort: News API first, then by similarity
        sorted_articles = sorted(
            similar_articles,
            key=lambda x: (
                0 if x.get("from_news_api", False) else 1,  # News API first
                -x.get("similarity", 0)  # Then by similarity (descending)
            )
        )
        
        for article in sorted_articles[:5]:  # Limit to 5 sources
            match_score = int(article.get("similarity", 0.8) * 100)
            source_name = article.get("source", "Unknown")
            
            # Add indicator if from News API
            if article.get("from_news_api", False):
                source_name = f"{source_name} (Fresh News)"
            
            sources.append({
                "name": source_name,
                "url": article.get("url", ""),
                "match": match_score
            })
        
        return sources
    
    def store_verification_result(
        self,
        input_type: str,
        input_content: str,
        verification_result: Dict[str, Any]
    ) -> Optional[str]:
        """
        Store verification result in MySQL
        
        Args:
            input_type: "url" or "text"
            input_content: Original input
            verification_result: Verification result dictionary
        
        Returns:
            Verification ID if successful
        """
        try:
            from app.database.connection import get_db
            from app.database.models import (
                Verification as VerificationModel,
                VerificationFactor as VerificationFactorModel,
                VerificationSource as VerificationSourceModel
            )
            
            verification_id = generate_uuid()
            
            # Convert verdict to enum
            verdict_str = verification_result.get("verdict", "suspicious")
            try:
                verdict_enum = VerdictEnum[verdict_str.upper()]
            except KeyError:
                verdict_enum = VerdictEnum.SUSPICIOUS
            
            with get_db() as db:
                # Create verification record
                verification = VerificationModel(
                    id=verification_id,
                    input_type=input_type,
                    input_content=input_content[:5000],  # Limit content length
                    score=verification_result.get("score", 0),
                    verdict=verdict_enum,
                    confidence=verification_result.get("confidence", 0),
                    summary=verification_result.get("summary", "")
                )
                db.add(verification)
                db.flush()  # Get ID before adding related records
                
                # Add factors
                for factor in verification_result.get("factors", []):
                    status_str = factor.get("status", "warning")
                    try:
                        status_enum = StatusEnum[status_str.upper()]
                    except KeyError:
                        status_enum = StatusEnum.WARNING
                    
                    factor_record = VerificationFactorModel(
                        id=generate_uuid(),
                        verification_id=verification_id,
                        name=factor.get("name", ""),
                        status=status_enum,
                        detail=factor.get("detail", "")
                    )
                    db.add(factor_record)
                
                # Add sources
                for source in verification_result.get("sources", []):
                    source_record = VerificationSourceModel(
                        id=generate_uuid(),
                        verification_id=verification_id,
                        name=source.get("name", ""),
                        url=source.get("url", ""),
                        match_score=source.get("match", 0)
                    )
                    db.add(source_record)
                
                db.commit()
                logger.info(f"Stored verification result: {verification_id}")
                return verification_id
                
        except Exception as e:
            logger.error(f"Error storing verification result: {e}")
            return None


# Global instance
fact_checker_agent = FactCheckerAgent()


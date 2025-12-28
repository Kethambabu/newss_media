"""
Credibility Analyzer Agent
Analyzes news articles and generates credibility scores with detailed factors
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from app.agents.base_agent import BaseAgent
from app.services.pinecone_service import pinecone_service
from app.services.embedding_service import embedding_service
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
from app.utils.logger import get_logger
from app.utils.helpers import generate_uuid

logger = get_logger("credibility_analyzer")


class CredibilityFactor:
    """Represents a credibility analysis factor"""
    
    def __init__(self, name: str, score: float, max_score: float, status: str, detail: str):
        """
        Initialize credibility factor
        
        Args:
            name: Factor name
            score: Points awarded (0 to max_score)
            max_score: Maximum possible points
            status: pass/warning/fail
            detail: Detailed explanation
        """
        self.name = name
        self.score = score
        self.max_score = max_score
        self.status = status
        self.detail = detail
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "score": round(self.score, 1),
            "max_score": self.max_score,
            "status": self.status,
            "detail": self.detail,
            "percentage": round((self.score / self.max_score * 100) if self.max_score > 0 else 0, 1)
        }


class CredibilityAnalyzerAgent(BaseAgent):
    """Agent for analyzing article credibility"""
    
    # Scoring weights
    SOURCE_REPUTATION_MAX = 30
    CROSS_REFERENCE_MAX = 25
    AUTHOR_VERIFICATION_MAX = 15
    FACT_CONSISTENCY_MAX = 20
    LANGUAGE_ANALYSIS_MAX = 10
    TOTAL_MAX = 100
    
    def __init__(self):
        """Initialize Credibility Analyzer Agent"""
        super().__init__(
            name="CredibilityAnalyzer",
            role="credibility_analyzer",
            agent_type="analysis",  # Use analysis type for complex reasoning
            max_retries=3
        )
        self.pinecone = pinecone_service
        self.embedding_service = embedding_service
        self.groq = groq_client
    
    def initialize(self) -> bool:
        """
        Initialize the agent
        
        Returns:
            bool: True if successful
        """
        if not super().initialize():
            return False
        
        logger.info("Credibility Analyzer Agent initialized successfully")
        return True
    
    def analyze_credibility(
        self,
        article: Dict[str, Any],
        article_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze article credibility and generate score
        
        Args:
            article: Article dictionary with title, content, source, author, etc.
            article_id: Optional article ID if already stored
        
        Returns:
            Credibility analysis result with score and factors
        """
        logger.info(f"Analyzing credibility for article: {article.get('title', '')[:50]}...")
        
        title = article.get("title", "")
        content = article.get("content", "") or article.get("summary", "")
        source = article.get("source", "")
        author = article.get("author", "")
        article_url = article.get("article_url", "")
        
        factors = []
        
        # 1. Source Reputation Check (0-30 points)
        source_factor = self._check_source_reputation(source, article_url)
        factors.append(source_factor)
        
        # 2. Cross-Reference Verification (0-25 points)
        cross_ref_factor, cross_ref_sources = self._check_cross_reference(title, content)
        factors.append(cross_ref_factor)
        
        # 3. Author Verification (0-15 points)
        author_factor = self._check_author_verification(author, source)
        factors.append(author_factor)
        
        # 4. Fact Consistency (0-20 points)
        fact_factor = self._check_fact_consistency(title, content)
        factors.append(fact_factor)
        
        # 5. Language Analysis (0-10 points)
        language_factor = self._check_language_patterns(title, content)
        factors.append(language_factor)
        
        # Calculate total score
        total_score = sum(factor.score for factor in factors)
        total_score = max(0, min(100, round(total_score)))  # Clamp to 0-100
        
        # Determine verdict
        verdict = self._determine_verdict(total_score)
        
        # Calculate confidence
        confidence = self._calculate_confidence(factors, total_score)
        
        # Generate summary
        summary = self._generate_summary(factors, total_score, verdict)
        
        # Prepare result
        result = {
            "score": total_score,
            "verdict": verdict,
            "confidence": confidence,
            "factors": [factor.to_dict() for factor in factors],
            "sources": cross_ref_sources,
            "summary": summary
        }
        
        logger.info(f"Credibility analysis complete: score={total_score}, verdict={verdict}")
        
        return result
    
    def _check_source_reputation(self, source: str, article_url: str) -> CredibilityFactor:
        """
        Check source reputation (0-30 points)
        
        Args:
            source: Source name
            article_url: Article URL
        
        Returns:
            CredibilityFactor with score and details
        """
        try:
            # Lazy import to avoid Python 3.13 issues
            from app.database.connection import get_db
            from app.database.models import Source as SourceModel
            
            score = 0
            status = "fail"
            detail = f"Source: {source}"
            
            # Look up source in database
            with get_db() as db:
                # Try to find by name
                source_record = db.query(SourceModel).filter(
                    SourceModel.name.ilike(f"%{source}%")
                ).first()
                
                # If not found by name, try by domain
                if not source_record and article_url:
                    from urllib.parse import urlparse
                    domain = urlparse(article_url).netloc
                    if domain:
                        source_record = db.query(SourceModel).filter(
                            SourceModel.domain.ilike(f"%{domain}%")
                        ).first()
                
                if source_record:
                    # Use database credibility score
                    db_score = source_record.credibility_score or 50
                    # Convert to 0-30 scale
                    score = (db_score / 100) * self.SOURCE_REPUTATION_MAX
                    status = "pass" if db_score >= 70 else "warning" if db_score >= 50 else "fail"
                    detail = f"Source '{source}' found in database with credibility score {db_score}/100"
                else:
                    # Unknown source - use heuristics
                    known_good_sources = [
                        "reuters", "ap", "bbc", "cnn", "the guardian", "new york times",
                        "washington post", "wall street journal", "associated press"
                    ]
                    known_bad_sources = [
                        "satire", "parody", "fake news", "conspiracy"
                    ]
                    
                    source_lower = source.lower()
                    if any(good in source_lower for good in known_good_sources):
                        score = self.SOURCE_REPUTATION_MAX * 0.8  # 80% for known good sources
                        status = "pass"
                        detail = f"Source '{source}' appears to be a reputable news source"
                    elif any(bad in source_lower for bad in known_bad_sources):
                        score = self.SOURCE_REPUTATION_MAX * 0.2  # 20% for known bad sources
                        status = "fail"
                        detail = f"Source '{source}' may be unreliable or satirical"
                    else:
                        score = self.SOURCE_REPUTATION_MAX * 0.5  # 50% for unknown sources
                        status = "warning"
                        detail = f"Source '{source}' not found in database - unknown reputation"
            
            return CredibilityFactor(
                name="Source Reputation",
                score=score,
                max_score=self.SOURCE_REPUTATION_MAX,
                status=status,
                detail=detail
            )
            
        except Exception as e:
            logger.error(f"Error checking source reputation: {e}")
            return CredibilityFactor(
                name="Source Reputation",
                score=self.SOURCE_REPUTATION_MAX * 0.5,
                max_score=self.SOURCE_REPUTATION_MAX,
                status="warning",
                detail=f"Could not verify source reputation: {str(e)}"
            )
    
    def _check_cross_reference(self, title: str, content: str) -> Tuple[CredibilityFactor, List[Dict[str, Any]]]:
        """
        Check cross-reference with similar articles (0-25 points)
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            Tuple of (CredibilityFactor, list of cross-reference sources)
        """
        try:
            if not self.pinecone._initialized:
                return CredibilityFactor(
                    name="Cross-Reference Check",
                    score=self.CROSS_REFERENCE_MAX * 0.5,
                    max_score=self.CROSS_REFERENCE_MAX,
                    status="warning",
                    detail="Pinecone not initialized - cannot perform cross-reference check"
                ), []
            
            # Generate embedding
            embedding = self.embedding_service.generate_article_embedding(
                title=title,
                content=content[:2000],
                summary=None
            )
            
            if not embedding:
                return CredibilityFactor(
                    name="Cross-Reference Check",
                    score=self.CROSS_REFERENCE_MAX * 0.5,
                    max_score=self.CROSS_REFERENCE_MAX,
                    status="warning",
                    detail="Could not generate embedding for cross-reference"
                ), []
            
            # Search for similar articles
            similar_articles = self.pinecone.search_similar_articles(
                query_vector=embedding,
                top_k=5,
                min_score=0.7
            )
            
            if not similar_articles:
                score = self.CROSS_REFERENCE_MAX * 0.3  # 30% - no similar articles found
                status = "warning"
                detail = "No similar articles found in database - cannot verify claims"
                return CredibilityFactor(
                    name="Cross-Reference Check",
                    score=score,
                    max_score=self.CROSS_REFERENCE_MAX,
                    status=status,
                    detail=detail
                ), []
            
            # Calculate score based on similarity and number of matches
            avg_similarity = sum(article.get("score", 0) for article in similar_articles) / len(similar_articles)
            match_count = len(similar_articles)
            
            # Score calculation: higher similarity and more matches = higher score
            similarity_score = avg_similarity * self.CROSS_REFERENCE_MAX
            match_bonus = min(5, match_count) * 2  # Bonus for multiple matches
            score = min(self.CROSS_REFERENCE_MAX, similarity_score + match_bonus)
            
            if avg_similarity >= 0.85 and match_count >= 3:
                status = "pass"
                detail = f"Found {match_count} similar articles with average similarity {avg_similarity:.2%}"
            elif avg_similarity >= 0.7:
                status = "warning"
                detail = f"Found {match_count} similar articles with moderate similarity {avg_similarity:.2%}"
            else:
                status = "warning"
                detail = f"Found {match_count} similar articles but low similarity {avg_similarity:.2%}"
            
            # Prepare cross-reference sources
            sources = []
            for article in similar_articles[:3]:  # Top 3 matches
                metadata = article.get("metadata", {})
                sources.append({
                    "name": metadata.get("source", "Unknown"),
                    "url": metadata.get("article_url", ""),
                    "match": round(article.get("score", 0) * 100)
                })
            
            return CredibilityFactor(
                name="Cross-Reference Check",
                score=score,
                max_score=self.CROSS_REFERENCE_MAX,
                status=status,
                detail=detail
            ), sources
            
        except Exception as e:
            logger.error(f"Error checking cross-reference: {e}")
            return CredibilityFactor(
                name="Cross-Reference Check",
                score=self.CROSS_REFERENCE_MAX * 0.5,
                max_score=self.CROSS_REFERENCE_MAX,
                status="warning",
                detail=f"Cross-reference check failed: {str(e)}"
            ), []
    
    def _check_author_verification(self, author: str, source: str) -> CredibilityFactor:
        """
        Check author verification (0-15 points)
        
        Args:
            author: Author name
            source: Source name
        
        Returns:
            CredibilityFactor
        """
        try:
            score = 0
            status = "warning"
            detail = ""
            
            if not author or author.strip() == "":
                score = self.AUTHOR_VERIFICATION_MAX * 0.3  # 30% - no author info
                status = "warning"
                detail = "No author information available"
            else:
                # Use Gemini to verify author credibility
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
                
                # Use AutoGen to process author verification
                try:
                    if not self._initialized:
                        if not self.initialize():
                            response = None
                        else:
                            response = self.process(prompt)
                    else:
                        response = self.process(prompt)
                except Exception as e:
                    logger.warning(f"AutoGen author verification failed: {e}")
                    response = None
                
                if response:
                    # Parse response
                    assessment = "unknown"
                    if "high" in response.lower():
                        assessment = "high"
                        score = self.AUTHOR_VERIFICATION_MAX * 0.9
                        status = "pass"
                    elif "medium" in response.lower():
                        assessment = "medium"
                        score = self.AUTHOR_VERIFICATION_MAX * 0.6
                        status = "warning"
                    elif "low" in response.lower():
                        assessment = "low"
                        score = self.AUTHOR_VERIFICATION_MAX * 0.3
                        status = "warning"
                    else:
                        score = self.AUTHOR_VERIFICATION_MAX * 0.5
                        status = "warning"
                    
                    detail = f"Author '{author}': {assessment} credibility. {response[:100]}"
                else:
                    # Fallback: use heuristics
                    if len(author.split()) >= 2:  # Full name
                        score = self.AUTHOR_VERIFICATION_MAX * 0.6
                        status = "warning"
                        detail = f"Author '{author}' appears to be a real name but cannot verify credibility"
                    else:
                        score = self.AUTHOR_VERIFICATION_MAX * 0.4
                        status = "warning"
                        detail = f"Author '{author}' - insufficient information for verification"
            
            return CredibilityFactor(
                name="Author Verification",
                score=score,
                max_score=self.AUTHOR_VERIFICATION_MAX,
                status=status,
                detail=detail
            )
            
        except Exception as e:
            logger.error(f"Error checking author: {e}")
            return CredibilityFactor(
                name="Author Verification",
                score=self.AUTHOR_VERIFICATION_MAX * 0.5,
                max_score=self.AUTHOR_VERIFICATION_MAX,
                status="warning",
                detail=f"Author verification failed: {str(e)}"
            )
    
    def _check_fact_consistency(self, title: str, content: str) -> CredibilityFactor:
        """
        Check fact consistency using Gemini (0-20 points)
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            CredibilityFactor
        """
        try:
            # Use Gemini Pro 1.5 for fact checking
            prompt = prompt_templates.fact_checking(
                claim_text=f"{title}\n\n{content[:1500]}"
            )
            
            # Use AutoGen to process fact consistency check
            try:
                if not self._initialized:
                    if not self.initialize():
                        response = None
                    else:
                        response = self.process(prompt)
                else:
                    response = self.process(prompt)
            except Exception as e:
                logger.warning(f"AutoGen fact consistency check failed: {e}")
                response = None
            
            if not response:
                return CredibilityFactor(
                    name="Fact Consistency",
                    score=self.FACT_CONSISTENCY_MAX * 0.5,
                    max_score=self.FACT_CONSISTENCY_MAX,
                    status="warning",
                    detail="Could not analyze fact consistency - API error"
                )
            
            # Parse response
            score = self.FACT_CONSISTENCY_MAX * 0.5  # Default 50%
            status = "warning"
            
            response_lower = response.lower()
            
            if "verdict: true" in response_lower or "factual" in response_lower:
                score = self.FACT_CONSISTENCY_MAX * 0.9
                status = "pass"
            elif "verdict: false" in response_lower or "misinformation" in response_lower:
                score = self.FACT_CONSISTENCY_MAX * 0.2
                status = "fail"
            elif "verdict: mixed" in response_lower:
                score = self.FACT_CONSISTENCY_MAX * 0.6
                status = "warning"
            elif "unverifiable" in response_lower:
                score = self.FACT_CONSISTENCY_MAX * 0.4
                status = "warning"
            
            # Extract confidence if mentioned
            confidence_match = re.search(r'confidence[:\s]+(\d+)', response_lower)
            if confidence_match:
                confidence = int(confidence_match.group(1))
                # Adjust score based on confidence
                score = score * (confidence / 100)
            
            detail = f"Fact consistency analysis: {response[:200]}"
            
            return CredibilityFactor(
                name="Fact Consistency",
                score=score,
                max_score=self.FACT_CONSISTENCY_MAX,
                status=status,
                detail=detail
            )
            
        except Exception as e:
            logger.error(f"Error checking fact consistency: {e}")
            return CredibilityFactor(
                name="Fact Consistency",
                score=self.FACT_CONSISTENCY_MAX * 0.5,
                max_score=self.FACT_CONSISTENCY_MAX,
                status="warning",
                detail=f"Fact consistency check failed: {str(e)}"
            )
    
    def _check_language_patterns(self, title: str, content: str) -> CredibilityFactor:
        """
        Check language patterns for emotional/manipulative language (0-10 points)
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            CredibilityFactor
        """
        try:
            # Use Gemini to analyze language patterns
            prompt = f"""Analyze the language patterns in this news article.

Title: {title}
Content: {content[:1000]}

Identify:
1. Emotional language (excessive use of emotional words)
2. Sensationalism (clickbait patterns)
3. Bias indicators (loaded language, one-sided reporting)
4. Manipulative techniques (all caps, excessive punctuation)

Provide:
- Language Quality: [objective/slightly_emotional/emotional/manipulative]
- Emotional Score: [0-100] (0 = objective, 100 = highly emotional)
- Reasoning: [brief explanation]

Format:
Quality: [objective/slightly_emotional/emotional/manipulative]
Emotional Score: [0-100]
Reasoning: [explanation]"""
            
            # Use AutoGen to process language pattern analysis
            try:
                if not self._initialized:
                    if not self.initialize():
                        response = None
                    else:
                        response = self.process(prompt)
                else:
                    response = self.process(prompt)
            except Exception as e:
                logger.warning(f"AutoGen language analysis failed: {e}")
                response = None
            
            if not response:
                return CredibilityFactor(
                    name="Language Analysis",
                    score=self.LANGUAGE_ANALYSIS_MAX * 0.5,
                    max_score=self.LANGUAGE_ANALYSIS_MAX,
                    status="warning",
                    detail="Could not analyze language patterns"
                )
            
            # Parse response
            score = self.LANGUAGE_ANALYSIS_MAX * 0.5
            status = "warning"
            
            response_lower = response.lower()
            
            # Check for quality indicators
            if "quality: objective" in response_lower:
                score = self.LANGUAGE_ANALYSIS_MAX * 0.95
                status = "pass"
            elif "quality: slightly_emotional" in response_lower:
                score = self.LANGUAGE_ANALYSIS_MAX * 0.7
                status = "warning"
            elif "quality: emotional" in response_lower:
                score = self.LANGUAGE_ANALYSIS_MAX * 0.4
                status = "warning"
            elif "quality: manipulative" in response_lower:
                score = self.LANGUAGE_ANALYSIS_MAX * 0.1
                status = "fail"
            
            # Extract emotional score if mentioned
            emotional_match = re.search(r'emotional score[:\s]+(\d+)', response_lower)
            if emotional_match:
                emotional_score = int(emotional_match.group(1))
                # Lower emotional score = higher credibility
                score = self.LANGUAGE_ANALYSIS_MAX * (1 - emotional_score / 100)
            
            detail = f"Language analysis: {response[:150]}"
            
            return CredibilityFactor(
                name="Language Analysis",
                score=score,
                max_score=self.LANGUAGE_ANALYSIS_MAX,
                status=status,
                detail=detail
            )
            
        except Exception as e:
            logger.error(f"Error checking language patterns: {e}")
            return CredibilityFactor(
                name="Language Analysis",
                score=self.LANGUAGE_ANALYSIS_MAX * 0.5,
                max_score=self.LANGUAGE_ANALYSIS_MAX,
                status="warning",
                detail=f"Language analysis failed: {str(e)}"
            )
    
    def _determine_verdict(self, score: float) -> str:
        """
        Determine verdict based on score
        
        Args:
            score: Total credibility score (0-100)
        
        Returns:
            Verdict: credible, suspicious, or fake
        """
        if score >= 70:
            return "credible"
        elif score >= 40:
            return "suspicious"
        else:
            return "fake"
    
    def _calculate_confidence(self, factors: List[CredibilityFactor], total_score: float) -> int:
        """
        Calculate confidence level (0-100)
        
        Args:
            factors: List of credibility factors
            total_score: Total credibility score
        
        Returns:
            Confidence score (0-100)
        """
        # Base confidence on score consistency and factor completeness
        factor_count = len(factors)
        complete_factors = sum(1 for f in factors if f.status != "warning" or f.score > 0)
        
        # Confidence increases with:
        # 1. Higher total score
        # 2. More complete factors
        # 3. Consistent factor scores
        
        base_confidence = total_score  # Start with score as base
        
        # Bonus for complete analysis
        completeness_bonus = (complete_factors / factor_count) * 10 if factor_count > 0 else 0
        
        # Check consistency (factors should be relatively close)
        if factor_count > 1:
            scores = [f.score / f.max_score for f in factors]
            avg_score = sum(scores) / len(scores)
            variance = sum((s - avg_score) ** 2 for s in scores) / len(scores)
            consistency_penalty = min(10, variance * 50)  # Penalty for high variance
            base_confidence -= consistency_penalty
        
        confidence = base_confidence + completeness_bonus
        confidence = max(0, min(100, round(confidence)))
        
        return confidence
    
    def _generate_summary(self, factors: List[CredibilityFactor], score: float, verdict: str) -> str:
        """
        Generate summary of credibility analysis
        
        Args:
            factors: List of credibility factors
            score: Total credibility score
            verdict: Verdict (credible/suspicious/fake)
        
        Returns:
            Summary string
        """
        summary_parts = []
        
        summary_parts.append(f"Overall credibility score: {score:.1f}/100 ({verdict.upper()})")
        
        # Add factor summaries
        for factor in factors:
            status_emoji = "✓" if factor.status == "pass" else "⚠" if factor.status == "warning" else "✗"
            summary_parts.append(f"{status_emoji} {factor.name}: {factor.score:.1f}/{factor.max_score} - {factor.detail[:80]}")
        
        return "\n".join(summary_parts)
    
    def update_article_credibility(
        self,
        article_id: str,
        credibility_result: Dict[str, Any]
    ) -> bool:
        """
        Update article credibility score in database
        
        Args:
            article_id: Article ID
            credibility_result: Credibility analysis result
        
        Returns:
            True if successful
        """
        try:
            # Lazy import
            from app.database.connection import get_db
            from app.database.models import Article as ArticleModel
            
            with get_db() as db:
                article = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
                if article:
                    article.credibility_score = credibility_result["score"]
                    db.commit()
                    logger.info(f"Updated credibility score for article {article_id}: {credibility_result['score']}")
                    return True
                else:
                    logger.warning(f"Article {article_id} not found in database")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to update article credibility: {e}")
            return False


# Global Credibility Analyzer Agent instance
credibility_analyzer_agent = CredibilityAnalyzerAgent()


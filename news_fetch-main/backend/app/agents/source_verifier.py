"""
Source Verifier Agent
Verifies news source credibility, domain authenticity, and author credentials
"""

import re
import ssl
import socket
from typing import Dict, Any, Optional, List
from urllib.parse import urlparse
from datetime import datetime, timedelta
from app.agents.base_agent import BaseAgent
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
from app.utils.logger import get_logger
from app.utils.helpers import generate_uuid

logger = get_logger("source_verifier")


class SourceVerifierAgent(BaseAgent):
    """Agent for verifying source credibility and domain authenticity"""
    
    # Known credible sources with high reputation
    HIGH_CREDIBILITY_SOURCES = [
        "reuters", "bbc", "cnn", "ap", "associated press",
        "the new york times", "the washington post", "the guardian",
        "bloomberg", "wall street journal", "npr", "pbs",
        "abc news", "cbs news", "nbc news", "fox news",
        "usa today", "time", "newsweek", "the economist"
    ]
    
    # Source categories
    SOURCE_CATEGORIES = [
        "News Agency", "Newspaper", "Magazine", "Broadcast",
        "Online News", "Blog", "Social Media", "Government",
        "Academic", "Non-Profit", "Other"
    ]
    
    def __init__(self):
        """Initialize Source Verifier Agent"""
        super().__init__(
            name="SourceVerifier",
            role="source_verifier",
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
        
        # Initialize source reputation database
        self._initialize_source_reputation_db()
        
        logger.info("Source Verifier Agent initialized successfully")
        return True
    
    def verify_source(
        self,
        source_name: Optional[str] = None,
        source_url: Optional[str] = None,
        author_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive source verification
        
        Args:
            source_name: Name of the news source
            source_url: URL of the source website
            author_name: Name of the author (optional)
        
        Returns:
            Source credibility assessment
        """
        logger.info(f"Verifying source: {source_name or source_url}")
        
        result = {
            "source_name": source_name or "Unknown",
            "source_url": source_url or "",
            "domain": "",
            "credibility_score": 50,
            "domain_verification": {},
            "reputation": {},
            "author_verification": {},
            "category": "Other",
            "is_verified": False,
            "warnings": [],
            "details": {}
        }
        
        # Extract domain from URL if provided
        domain = None
        if source_url:
            domain = self._extract_domain(source_url)
            result["domain"] = domain
        
        # 1. Domain Verification
        if domain:
            domain_result = self._verify_domain(domain)
            result["domain_verification"] = domain_result
            result["warnings"].extend(domain_result.get("warnings", []))
        
        # 2. Source Reputation Check
        if source_name:
            reputation_result = self._check_source_reputation(source_name, domain)
            result["reputation"] = reputation_result
            result["credibility_score"] = reputation_result.get("score", 50)
            result["category"] = reputation_result.get("category", "Other")
            result["is_verified"] = reputation_result.get("is_verified", False)
        
        # 3. Author Credentials Verification (if provided)
        if author_name:
            author_result = self._verify_author_credentials(author_name, source_name)
            result["author_verification"] = author_result
            if not author_result.get("verified", False):
                result["warnings"].append("Author credentials could not be verified")
        
        # 4. Store source information in database
        source_id = self._store_source_info(result)
        result["source_id"] = source_id
        
        logger.info(f"Source verification complete: {result['credibility_score']}/100")
        return result
    
    def _extract_domain(self, url: str) -> Optional[str]:
        """Extract domain from URL"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.replace("www.", "")
            return domain.lower() if domain else None
        except Exception as e:
            logger.warning(f"Error extracting domain from URL: {e}")
            return None
    
    def _verify_domain(
        self,
        domain: str
    ) -> Dict[str, Any]:
        """
        Verify domain authenticity, SSL, and age
        
        Args:
            domain: Domain name to verify
        
        Returns:
            Domain verification result
        """
        result = {
            "domain": domain,
            "is_authentic": False,
            "has_ssl": False,
            "ssl_valid": False,
            "domain_age_days": None,
            "warnings": [],
            "details": {}
        }
        
        try:
            # 1. Check domain authenticity (basic check)
            result["is_authentic"] = self._check_domain_authenticity(domain)
            
            # 2. Check SSL certificate
            ssl_result = self._check_ssl_certificate(domain)
            result["has_ssl"] = ssl_result.get("has_ssl", False)
            result["ssl_valid"] = ssl_result.get("is_valid", False)
            if not result["ssl_valid"] and result["has_ssl"]:
                result["warnings"].append("SSL certificate issues detected")
            
            # 3. Check domain age (simplified - would need WHOIS API in production)
            domain_age = self._check_domain_age(domain)
            result["domain_age_days"] = domain_age
            if domain_age and domain_age < 365:
                result["warnings"].append(f"Domain is relatively new ({domain_age} days old)")
            
            result["details"] = {
                "ssl_info": ssl_result.get("details", {}),
                "authenticity_score": 100 if result["is_authentic"] else 50
            }
            
        except Exception as e:
            logger.error(f"Error verifying domain: {e}")
            result["warnings"].append(f"Domain verification error: {str(e)}")
        
        return result
    
    def _check_domain_authenticity(self, domain: str) -> bool:
        """Check if domain appears authentic"""
        # Basic checks
        suspicious_patterns = [
            r'[0-9]{4,}',  # Many numbers
            r'[a-z]{1,2}[0-9]{3,}',  # Short letters + many numbers
            r'bit\.ly|tinyurl|goo\.gl',  # URL shorteners
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, domain):
                return False
        
        # Check for common TLDs
        valid_tlds = ['.com', '.org', '.net', '.edu', '.gov', '.co.uk', '.io', '.news']
        has_valid_tld = any(domain.endswith(tld) for tld in valid_tlds)
        
        return has_valid_tld and len(domain.split('.')) >= 2
    
    def _check_ssl_certificate(self, domain: str) -> Dict[str, Any]:
        """Check SSL certificate validity"""
        result = {
            "has_ssl": False,
            "is_valid": False,
            "details": {}
        }
        
        try:
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    result["has_ssl"] = True
                    cert = ssock.getpeercert()
                    
                    # Check certificate validity
                    import ssl as ssl_module
                    from datetime import datetime
                    
                    # Parse certificate expiration
                    not_after = cert.get('notAfter')
                    if not_after:
                        exp_date = datetime.strptime(not_after, '%b %d %H:%M:%S %Y %Z')
                        days_until_expiry = (exp_date - datetime.utcnow()).days
                        
                        result["is_valid"] = days_until_expiry > 0
                        result["details"] = {
                            "issuer": dict(x[0] for x in cert.get('issuer', [])),
                            "expires": not_after,
                            "days_until_expiry": days_until_expiry
                        }
                        
                        if days_until_expiry < 30:
                            result["details"]["warning"] = "SSL certificate expiring soon"
                    
        except socket.timeout:
            result["details"]["error"] = "Connection timeout"
        except socket.gaierror:
            result["details"]["error"] = "Domain not found"
        except ssl.SSLError as e:
            result["has_ssl"] = True
            result["is_valid"] = False
            result["details"]["error"] = f"SSL error: {str(e)}"
        except Exception as e:
            result["details"]["error"] = f"Unexpected error: {str(e)}"
        
        return result
    
    def _check_domain_age(self, domain: str) -> Optional[int]:
        """
        Check domain age (simplified version)
        In production, would use WHOIS API
        """
        # This is a placeholder - in production, use WHOIS API
        # For now, return None to indicate age cannot be determined
        # Known domains can be hardcoded or fetched from database
        return None
    
    def _check_source_reputation(
        self,
        source_name: str,
        domain: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Check source reputation from database and known sources
        
        Args:
            source_name: Name of the source
            domain: Domain name (optional)
        
        Returns:
            Reputation assessment
        """
        result = {
            "source_name": source_name,
            "score": 50,
            "category": "Other",
            "is_verified": False,
            "is_known": False,
            "details": {}
        }
        
        # Check database first
        db_source = self._get_source_from_db(source_name, domain)
        
        if db_source:
            result["score"] = db_source.get("credibility_score", 50)
            result["category"] = db_source.get("category", "Other")
            result["is_verified"] = True
            result["is_known"] = True
            result["details"]["from_database"] = True
            return result
        
        # Check against known high-credibility sources
        source_lower = source_name.lower()
        for known_source in self.HIGH_CREDIBILITY_SOURCES:
            if known_source in source_lower:
                result["score"] = 90
                result["category"] = self._categorize_source(source_name)
                result["is_verified"] = True
                result["is_known"] = True
                result["details"]["known_source"] = True
                
                # Store in database for future use
                self._store_source_info({
                    "source_name": source_name,
                    "domain": domain,
                    "credibility_score": 90,
                    "category": result["category"]
                })
                return result
        
        # Use AutoGen to assess source reputation
        try:
            if not self._initialized:
                if not self.initialize():
                    return result
            
            prompt = f"""Assess the credibility and reputation of this news source.

Source Name: {source_name}
Domain: {domain or "Unknown"}

Provide:
1. Credibility Score: [0-100]
2. Category: [News Agency/Newspaper/Magazine/Broadcast/Online News/Blog/Other]
3. Is Verified: [true/false]
4. Assessment: [brief explanation]

Format:
Score: [0-100]
Category: [category name]
Verified: [true/false]
Assessment: [explanation]"""
            
            response = self.process(prompt)
            
            if response:
                # Parse response
                score_match = re.search(r'Score:\s*(\d+)', response, re.IGNORECASE)
                category_match = re.search(r'Category:\s*([^\n]+)', response, re.IGNORECASE)
                verified_match = re.search(r'Verified:\s*(true|false)', response, re.IGNORECASE)
                
                if score_match:
                    result["score"] = min(100, max(0, int(score_match.group(1))))
                
                if category_match:
                    category = category_match.group(1).strip()
                    if category in self.SOURCE_CATEGORIES:
                        result["category"] = category
                
                if verified_match:
                    result["is_verified"] = verified_match.group(1).lower() == "true"
                
                result["details"]["ai_assessment"] = response[:200]
                
        except Exception as e:
            logger.warning(f"Error assessing source reputation with AI: {e}")
        
        return result
    
    def _categorize_source(self, source_name: str) -> str:
        """Categorize source based on name patterns"""
        source_lower = source_name.lower()
        
        if any(word in source_lower for word in ["news", "times", "post", "tribune", "herald"]):
            return "Newspaper"
        elif any(word in source_lower for word in ["tv", "television", "broadcast", "channel"]):
            return "Broadcast"
        elif any(word in source_lower for word in ["magazine", "weekly", "monthly"]):
            return "Magazine"
        elif any(word in source_lower for word in ["agency", "press", "wire"]):
            return "News Agency"
        elif any(word in source_lower for word in ["blog", "medium"]):
            return "Blog"
        else:
            return "Online News"
    
    def _verify_author_credentials(
        self,
        author_name: str,
        source_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify author credentials using AutoGen
        
        Args:
            author_name: Name of the author
            source_name: Source name (optional)
        
        Returns:
            Author verification result
        """
        result = {
            "author_name": author_name,
            "verified": False,
            "credibility_score": 50,
            "details": {}
        }
        
        if not author_name or len(author_name.strip()) < 3:
            result["details"]["error"] = "Invalid author name"
            return result
        
        try:
            if not self._initialized:
                if not self.initialize():
                    return result
            
            prompt = f"""Verify the credentials of this news author.

Author Name: {author_name}
Source: {source_name or "Unknown"}

Assess:
1. Is this a known journalist or reporter?
2. Does the author have a credible track record?
3. Is the author associated with reputable news organizations?

Provide:
- Verified: [true/false]
- Credibility Score: [0-100]
- Assessment: [brief explanation]

Format:
Verified: [true/false]
Score: [0-100]
Assessment: [explanation]"""
            
            response = self.process(prompt)
            
            if response:
                verified_match = re.search(r'Verified:\s*(true|false)', response, re.IGNORECASE)
                score_match = re.search(r'Score:\s*(\d+)', response, re.IGNORECASE)
                
                if verified_match:
                    result["verified"] = verified_match.group(1).lower() == "true"
                
                if score_match:
                    result["credibility_score"] = min(100, max(0, int(score_match.group(1))))
                
                result["details"]["assessment"] = response[:300]
            else:
                # Fallback: basic heuristics
                if len(author_name.split()) >= 2:
                    result["verified"] = True
                    result["credibility_score"] = 60
                    result["details"]["fallback"] = "Basic name validation passed"
                
        except Exception as e:
            logger.warning(f"Error verifying author credentials: {e}")
            result["details"]["error"] = str(e)
        
        return result
    
    def _get_source_from_db(
        self,
        source_name: str,
        domain: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Get source information from database"""
        try:
            from app.database.connection import get_db
            from app.database.models import Source as SourceModel
            
            with get_db() as db:
                # Try to find by name first
                source = db.query(SourceModel).filter(
                    SourceModel.name.ilike(f"%{source_name}%")
                ).first()
                
                if not source and domain:
                    # Try to find by domain
                    source = db.query(SourceModel).filter(
                        SourceModel.domain == domain
                    ).first()
                
                if source:
                    return {
                        "id": source.id,
                        "name": source.name,
                        "domain": source.domain,
                        "credibility_score": source.credibility_score or 50,
                        "category": getattr(source, 'category', None) or "Other",
                        "description": source.description
                    }
                
        except Exception as e:
            logger.warning(f"Error fetching source from database: {e}")
        
        return None
    
    def _store_source_info(self, source_data: Dict[str, Any]) -> Optional[int]:
        """
        Store or update source information in database
        
        Args:
            source_data: Source information dictionary
        
        Returns:
            Source ID if successful
        """
        try:
            from app.database.connection import get_db
            from app.database.models import Source as SourceModel
            
            source_name = source_data.get("source_name", "")
            domain = source_data.get("domain", "")
            credibility_score = source_data.get("credibility_score", 50)
            category = source_data.get("category", "Other")
            
            if not source_name:
                return None
            
            with get_db() as db:
                # Check if source exists
                existing = db.query(SourceModel).filter(
                    SourceModel.name == source_name
                ).first()
                
                if existing:
                    # Update existing source
                    existing.credibility_score = credibility_score
                    if domain:
                        existing.domain = domain
                    # Note: category field may not exist in current schema
                    # if hasattr(existing, 'category'):
                    #     existing.category = category
                    existing.updated_at = datetime.utcnow()
                    db.commit()
                    logger.info(f"Updated source in database: {source_name}")
                    return existing.id
                else:
                    # Create new source
                    new_source = SourceModel(
                        name=source_name,
                        domain=domain if domain else None,
                        credibility_score=credibility_score,
                        description=source_data.get("details", {}).get("assessment", "")
                    )
                    db.add(new_source)
                    db.commit()
                    db.refresh(new_source)
                    logger.info(f"Stored new source in database: {source_name}")
                    return new_source.id
                    
        except Exception as e:
            logger.error(f"Error storing source information: {e}")
            return None
    
    def _initialize_source_reputation_db(self):
        """Initialize source reputation database with known sources"""
        try:
            from app.database.connection import get_db
            from app.database.models import Source as SourceModel
            
            with get_db() as db:
                # Check if we already have sources
                count = db.query(SourceModel).count()
                
                if count == 0:
                    logger.info("Initializing source reputation database...")
                    
                    # Add known high-credibility sources
                    known_sources = [
                        {"name": "Reuters", "domain": "reuters.com", "score": 95, "category": "News Agency"},
                        {"name": "BBC News", "domain": "bbc.com", "score": 95, "category": "Broadcast"},
                        {"name": "Associated Press", "domain": "ap.org", "score": 95, "category": "News Agency"},
                        {"name": "The New York Times", "domain": "nytimes.com", "score": 93, "category": "Newspaper"},
                        {"name": "The Washington Post", "domain": "washingtonpost.com", "score": 93, "category": "Newspaper"},
                        {"name": "The Guardian", "domain": "theguardian.com", "score": 92, "category": "Newspaper"},
                        {"name": "CNN", "domain": "cnn.com", "score": 90, "category": "Broadcast"},
                        {"name": "Bloomberg", "domain": "bloomberg.com", "score": 92, "category": "News Agency"},
                        {"name": "Wall Street Journal", "domain": "wsj.com", "score": 93, "category": "Newspaper"},
                        {"name": "NPR", "domain": "npr.org", "score": 92, "category": "Broadcast"},
                    ]
                    
                    for source_info in known_sources:
                        existing = db.query(SourceModel).filter(
                            SourceModel.name == source_info["name"]
                        ).first()
                        
                        if not existing:
                            new_source = SourceModel(
                                name=source_info["name"],
                                domain=source_info["domain"],
                                credibility_score=source_info["score"],
                                description=f"Known {source_info['category']} with high credibility"
                            )
                            db.add(new_source)
                    
                    db.commit()
                    logger.info(f"Initialized {len(known_sources)} known sources")
                else:
                    logger.info(f"Source reputation database already has {count} sources")
                    
        except Exception as e:
            logger.warning(f"Error initializing source reputation database: {e}")


# Global instance
source_verifier_agent = SourceVerifierAgent()


"""
Prompt Templates for Different Agent Types
Pre-defined prompts for various AI agent tasks
"""

from typing import Dict, Any


class PromptTemplates:
    """Collection of prompt templates for different agent types"""
    
    @staticmethod
    def credibility_analysis(article_title: str, article_content: str, source: str) -> str:
        """Prompt for credibility analysis"""
        return f"""Analyze the credibility of the following news article.

Title: {article_title}
Source: {source}
Content: {article_content[:2000]}

Evaluate the article's credibility based on:
1. Source reputation and reliability
2. Factual consistency and accuracy
3. Author credibility (if available)
4. Language patterns (emotional, biased, or neutral)
5. Cross-reference potential with known facts

Provide a credibility score from 0-100 and brief explanation.
Format your response as:
Score: [0-100]
Explanation: [brief explanation]"""
    
    @staticmethod
    def sentiment_analysis(article_title: str, article_content: str) -> str:
        """Prompt for sentiment analysis"""
        return f"""Analyze the sentiment of the following news article.

Title: {article_title}
Content: {article_content[:2000]}

Determine the overall sentiment as:
- positive: Optimistic, favorable, or positive tone
- neutral: Factual, balanced, or objective reporting
- negative: Pessimistic, critical, or negative tone

Also provide a confidence score (0-100) indicating how confident you are in this classification.

Format your response as:
Sentiment: [positive/neutral/negative]
Confidence: [0-100]
Reasoning: [brief explanation]"""
    
    @staticmethod
    def category_classification(article_title: str, article_content: str) -> str:
        """Prompt for category classification"""
        return f"""Classify the following news article into one or more categories.

Title: {article_title}
Content: {article_content[:2000]}

Available categories:
- Technology
- Politics
- Environment
- Finance
- Health
- Sports
- Entertainment
- Science
- Education
- Other

Provide:
1. Primary category (most relevant)
2. Secondary categories (if applicable, comma-separated)
3. Confidence score (0-100)

Format your response as:
Primary: [category name]
Secondary: [category1, category2] or None
Confidence: [0-100]"""
    
    @staticmethod
    def breaking_news_detection(article_title: str, article_content: str, published_time: str, source: str) -> str:
        """Prompt for breaking news detection"""
        return f"""Determine if this is breaking news and assign priority level.

Title: {article_title}
Source: {source}
Published: {published_time}
Content: {article_content[:2000]}

Breaking news criteria:
- Recent events (within last 30 minutes)
- High impact or urgency
- Source authority
- Public interest level

Priority levels:
- critical: Government actions, disasters, major events
- high: Business news, technology breakthroughs, health alerts
- medium: General news updates

Provide:
1. Is breaking news: [true/false]
2. Priority: [critical/high/medium] or None if not breaking
3. Reasoning: [brief explanation]

Format your response as:
Breaking: [true/false]
Priority: [critical/high/medium/None]
Reasoning: [explanation]"""
    
    @staticmethod
    def fact_checking(claim_text: str, article_content: str = None) -> str:
        """Prompt for fact checking"""
        return f"""Fact-check the following claim.

Claim: {claim_text}
{f"Article Context: {article_content[:1500]}" if article_content else ""}

Analyze:
1. Factual accuracy
2. Supporting evidence
3. Potential misinformation indicators
4. Cross-reference potential

Provide:
1. Verdict: [true/false/mixed/unverifiable]
2. Confidence: [0-100]
3. Evidence: [brief explanation]
4. Red flags: [any suspicious patterns]

Format your response as:
Verdict: [true/false/mixed/unverifiable]
Confidence: [0-100]
Evidence: [explanation]
Red Flags: [list any concerns]"""
    
    @staticmethod
    def source_verification(source_name: str, domain: str = None) -> str:
        """Prompt for source verification"""
        return f"""Verify the credibility of this news source.

Source Name: {source_name}
{f"Domain: {domain}" if domain else ""}

Evaluate:
1. Source reputation
2. Known credibility score
3. Domain authenticity
4. Historical accuracy
5. Bias indicators

Provide:
1. Credibility Score: [0-100]
2. Reputation: [excellent/good/moderate/poor/unknown]
3. Verification: [verified/unverified/suspicious]
4. Notes: [any relevant information]

Format your response as:
Score: [0-100]
Reputation: [rating]
Verification: [status]
Notes: [information]"""
    
    @staticmethod
    def trend_analysis(articles_summary: str) -> str:
        """Prompt for trend analysis"""
        return f"""Analyze trending topics from the following articles summary.

Articles Summary:
{articles_summary[:3000]}

Identify:
1. Top trending topics (extract key topics/entities)
2. Mention frequency patterns
3. Sentiment per topic
4. Emerging trends

Provide a list of trending topics with:
- Topic name
- Mention count estimate
- Sentiment (positive/neutral/negative)
- Trend direction (rising/stable/declining)

Format as JSON-like structure:
Topics:
1. [topic name] - Mentions: [count] - Sentiment: [sentiment] - Trend: [direction]
2. [topic name] - Mentions: [count] - Sentiment: [sentiment] - Trend: [direction]
..."""
    
    @staticmethod
    def article_summary(article_title: str, article_content: str) -> str:
        """Prompt for article summarization"""
        return f"""Create a concise summary of the following news article.

Title: {article_title}
Content: {article_content}

Provide:
1. A 2-3 sentence summary
2. Key points (3-5 bullet points)
3. Main entities mentioned

Format your response as:
Summary: [2-3 sentences]
Key Points:
- [point 1]
- [point 2]
- [point 3]
Entities: [comma-separated list]"""
    
    @staticmethod
    def duplicate_detection(article_title: str, article_content: str) -> str:
        """Prompt for duplicate detection analysis"""
        return f"""Analyze if this article is similar to previously seen articles.

Title: {article_title}
Content: {article_content[:2000]}

Determine:
1. Similarity to known articles (high/medium/low)
2. Key distinguishing features
3. Whether this is likely a duplicate

Format your response as:
Similarity: [high/medium/low]
Distinctive Features: [key differences]
Duplicate Likelihood: [high/medium/low]"""


# Global prompt templates instance
prompt_templates = PromptTemplates()


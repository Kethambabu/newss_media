"""
Verification API Routes
Endpoints for news verification

Phase 3.3: Verification Endpoints Implementation
"""

import asyncio
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from app.api.schemas import VerificationRequest, VerificationResult, VerificationFactor, VerificationSource
from app.database.connection import get_db_session
from app.database.models import (
    Verification as VerificationModel,
    VerificationFactor as VerificationFactorModel,
    VerificationSource as VerificationSourceModel,
    VerdictEnum,
    StatusEnum
)
from app.agents import fact_checker_agent
from app.utils.logger import get_logger
from app.utils.helpers import generate_uuid

logger = get_logger("verification_api")

router = APIRouter()


def _convert_db_verification_to_schema(db_verification: VerificationModel) -> VerificationResult:
    """
    Convert database Verification model to API VerificationResult schema
    
    Args:
        db_verification: Database verification model
        
    Returns:
        VerificationResult schema instance
    """
    # Convert factors
    factors = []
    for factor in db_verification.factors:
        factors.append(VerificationFactor(
            name=factor.name,
            status=factor.status.value if factor.status else "warning",
            detail=factor.detail or ""
        ))
    
    # Convert sources
    sources = []
    for source in db_verification.sources:
        sources.append(VerificationSource(
            name=source.name,
            url=source.url or "",
            match=source.match_score or 0
        ))
    
    return VerificationResult(
        score=db_verification.score or 0,
        verdict=db_verification.verdict.value if db_verification.verdict else "suspicious",
        confidence=db_verification.confidence or 0,
        factors=factors,
        sources=sources,
        summary=db_verification.summary or "No summary available"
    )


@router.post(
    "/verify",
    response_model=VerificationResult,
    summary="Verify News Article",
    description="""
    Verify a news article from URL or text using multi-agent verification workflow.
    
    This endpoint triggers a comprehensive fact-checking process using multiple AI agents:
    1. **Content Extraction**: Extracts article content from URL (if provided)
    2. **Fact Checking**: Analyzes claims and verifies facts
    3. **Credibility Analysis**: Assesses source credibility and reputation
    4. **Source Verification**: Verifies source authenticity
    5. **Cross-Reference Search**: Searches for similar claims in database
    
    **Request Body:**
    - `type`: Input type - `"url"` or `"text"`
    - `content`: URL string or text content to verify
    
    **Response:**
    Returns verification result with:
    - `score`: Credibility score (0-100)
    - `verdict`: Verification verdict - `credible`, `suspicious`, or `fake`
    - `confidence`: Confidence level (0-100)
    - `factors`: List of verification factors with status
    - `sources`: Cross-referenced sources
    - `summary`: Verification summary
    
    **Processing Time:**
    The verification process may take up to 30 seconds. The request will timeout after 30 seconds.
    
    **Example Request:**
    ```json
    {
      "type": "url",
      "content": "https://example.com/news-article"
    }
    ```
    
    **Example Response:**
    ```json
    {
      "score": 87,
      "verdict": "credible",
      "confidence": 92,
      "factors": [
        {
          "name": "Source Reputation",
          "status": "pass",
          "detail": "Source is reputable and verified"
        }
      ],
      "sources": [
        {
          "name": "Reuters",
          "url": "https://reuters.com/article",
          "match": 87
        }
      ],
      "summary": "Article appears credible based on source reputation and fact-checking."
    }
    ```
    """,
    responses={
        200: {
            "description": "Successfully verified article",
            "content": {
                "application/json": {
                    "example": {
                        "score": 87,
                        "verdict": "credible",
                        "confidence": 92,
                        "factors": [
                            {
                                "name": "Source Reputation",
                                "status": "pass",
                                "detail": "Source is reputable and verified"
                            }
                        ],
                        "sources": [
                            {
                                "name": "Reuters",
                                "url": "https://reuters.com/article",
                                "match": 87
                            }
                        ],
                        "summary": "Article appears credible based on source reputation and fact-checking."
                    }
                }
            }
        },
        400: {
            "description": "Bad Request - Invalid input",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to extract content from URL: [error message]"
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Verification workflow failed: [error message]"
                    }
                }
            }
        },
        504: {
            "description": "Gateway Timeout - Verification process exceeded timeout",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Verification request timed out. Please try again with a shorter input."
                    }
                }
            }
        }
    }
)
async def verify_news(
    request: VerificationRequest,
    db: Session = Depends(get_db_session)
):
    logger.info("🔵 verify_news function CALLED - This is the NEW implementation")
    try:
        logger.info(f"Verification request received: type={request.type}, content_length={len(request.content)}")
        
        # Step 1: Extract content if URL
        article_data = None
        if request.type == "url":
            logger.info(f"Extracting content from URL: {request.content[:100]}...")
            try:
                # Use News Fetcher Agent to extract content from URL
                # For now, use Fact Checker's built-in extraction
                # In production, you could use News Fetcher Agent here
                article_data = fact_checker_agent._extract_content_from_url(request.content)
            except Exception as e:
                logger.error(f"Error extracting content from URL: {e}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to extract content from URL: {str(e)}"
                )
        
        # Step 2: Use Fact Checker Agent for comprehensive verification
        # This agent already orchestrates fact checking, source verification, and credibility analysis
        logger.info("Starting fact-checking workflow...")
        try:
            # Add timeout handling (90 seconds max for complex verifications)
            try:
                # Run verification with timeout
                verification_result = await asyncio.wait_for(
                    asyncio.to_thread(
                        fact_checker_agent.verify,
                        request.type,
                        request.content
                    ),
                    timeout=90.0  # Increased from 30 to 90 seconds for complex verifications
                )
            except asyncio.TimeoutError:
                logger.error("Verification workflow timed out after 90 seconds")
                raise HTTPException(
                    status_code=504,
                    detail="Verification request timed out. The verification process is taking longer than expected. Please try again or use a shorter input."
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Fact-checking failed: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Verification workflow failed: {str(e)}"
            )
        
        # Step 3: Enhance with additional agent results if needed
        # The Fact Checker already does comprehensive verification, but we can add more agents
        
        # Step 4: Store verification in database
        verification_id = generate_uuid()
        try:
            # Convert verdict string to enum
            verdict_enum = VerdictEnum.CREDIBLE
            if verification_result["verdict"] == "suspicious":
                verdict_enum = VerdictEnum.SUSPICIOUS
            elif verification_result["verdict"] == "fake":
                verdict_enum = VerdictEnum.FAKE
            
            # Create verification record
            db_verification = VerificationModel(
                id=verification_id,
                input_type=request.type,
                input_content=request.content[:5000],  # Limit content length
                score=verification_result["score"],
                verdict=verdict_enum,
                confidence=verification_result["confidence"],
                summary=verification_result["summary"][:1000] if verification_result.get("summary") else "No summary",
                created_at=datetime.utcnow()
            )
            
            db.add(db_verification)
            db.flush()  # Flush to get the ID
            
            # Add factors
            for factor_data in verification_result.get("factors", []):
                # Convert status string to enum
                status_enum = StatusEnum.PASS
                if factor_data.get("status") == "warning":
                    status_enum = StatusEnum.WARNING
                elif factor_data.get("status") == "fail":
                    status_enum = StatusEnum.FAIL
                
                factor = VerificationFactorModel(
                    id=generate_uuid(),
                    verification_id=verification_id,
                    name=factor_data.get("name", "Unknown Factor"),
                    status=status_enum,
                    detail=factor_data.get("detail", "")[:1000] if factor_data.get("detail") else ""
                )
                db.add(factor)
            
            # Add sources
            for source_data in verification_result.get("sources", []):
                source = VerificationSourceModel(
                    id=generate_uuid(),
                    verification_id=verification_id,
                    name=source_data.get("name", "Unknown Source"),
                    url=source_data.get("url", "")[:500] if source_data.get("url") else None,
                    match_score=source_data.get("match", 0)
                )
                db.add(source)
            
            db.commit()
            logger.info(f"Verification stored in database: {verification_id}")
            
        except Exception as db_error:
            db.rollback()
            logger.error(f"Error storing verification in database: {db_error}", exc_info=True)
            # Continue even if database storage fails - return result anyway
        
        # Step 5: Convert to schema and return
        # Create VerificationResult from agent result
        factors = [
            VerificationFactor(
                name=f.get("name", "Unknown"),
                status=f.get("status", "warning"),
                detail=f.get("detail", "")
            )
            for f in verification_result.get("factors", [])
        ]
        
        sources = [
            VerificationSource(
                name=s.get("name", "Unknown"),
                url=s.get("url", ""),
                match=s.get("match", 0)
            )
            for s in verification_result.get("sources", [])
        ]
        
        result = VerificationResult(
            score=verification_result["score"],
            verdict=verification_result["verdict"],
            confidence=verification_result["confidence"],
            factors=factors,
            sources=sources,
            summary=verification_result.get("summary", "Verification completed")
        )
        
        logger.info(f"Verification complete: score={result.score}, verdict={result.verdict}, id={verification_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in verification workflow: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Verification failed: {str(e)}"
        )


@router.get(
    "/verify/{verification_id}",
    response_model=VerificationResult,
    summary="Get Verification Result",
    description="""
    Get a past verification result by its unique identifier.
    
    Retrieves a previously completed verification from the database, including
    all verification factors, sources, and the final verdict.
    
    **Path Parameters:**
    - `verification_id`: Unique verification identifier (UUID format)
    
    **Example Request:**
    ```
    GET /api/v1/news/verify/123e4567-e89b-12d3-a456-426614174000
    ```
    
    **Example Response:**
    ```json
    {
      "score": 87,
      "verdict": "credible",
      "confidence": 92,
      "factors": [
        {
          "name": "Source Reputation",
          "status": "pass",
          "detail": "Source is reputable and verified"
        }
      ],
      "sources": [
        {
          "name": "Reuters",
          "url": "https://reuters.com/article",
          "match": 87
        }
      ],
      "summary": "Article appears credible based on source reputation and fact-checking."
    }
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved verification result",
            "content": {
                "application/json": {
                    "example": {
                        "score": 87,
                        "verdict": "credible",
                        "confidence": 92,
                        "factors": [
                            {
                                "name": "Source Reputation",
                                "status": "pass",
                                "detail": "Source is reputable and verified"
                            }
                        ],
                        "sources": [
                            {
                                "name": "Reuters",
                                "url": "https://reuters.com/article",
                                "match": 87
                            }
                        ],
                        "summary": "Article appears credible based on source reputation and fact-checking."
                    }
                }
            }
        },
        404: {
            "description": "Verification not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Verification with ID '123e4567-e89b-12d3-a456-426614174000' not found"
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to retrieve verification"
                    }
                }
            }
        }
    }
)
async def get_verification(
    verification_id: str,
    db: Session = Depends(get_db_session)
):
    logger.info("🔵 get_verification function CALLED - This is the NEW implementation")
    try:
        logger.info(f"Retrieving verification: {verification_id}")
        
        # Query verification from database
        db_verification = db.query(VerificationModel).filter(
            VerificationModel.id == verification_id
        ).first()
        
        if not db_verification:
            raise HTTPException(
                status_code=404,
                detail=f"Verification with ID '{verification_id}' not found"
            )
        
        # Convert to schema
        result = _convert_db_verification_to_schema(db_verification)
        
        logger.info(f"Retrieved verification: {verification_id} (score={result.score}, verdict={result.verdict})")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving verification {verification_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve verification: {str(e)}"
        )


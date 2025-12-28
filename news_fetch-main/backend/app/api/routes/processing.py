"""
Article Processing API Routes
Endpoints for processing articles through analysis pipeline
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.database.connection import get_db_session
from app.database.models import Article as ArticleModel
from app.tasks.article_processor import article_processor
from app.utils.logger import get_logger

logger = get_logger("processing_api")

router = APIRouter()


@router.post(
    "/process-unprocessed",
    summary="Process Unprocessed Articles",
    description="""
    Process articles that don't have credibility scores or sentiment analysis.
    
    This endpoint finds articles without analysis and processes them through
    the complete agent pipeline (credibility analyzer, sentiment analyzer, etc.).
    
    **Query Parameters:**
    - `limit`: Maximum number of articles to process (default: 50)
    - `force`: Force reprocess even if already processed (default: false)
    
    **Response:**
    Returns processing results with counts of processed articles.
    """,
)
async def process_unprocessed_articles(
    limit: int = 50,
    force: bool = False,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db_session)
):
    """
    Process articles that don't have credibility scores or sentiment analysis
    """
    try:
        logger.info(f"Processing unprocessed articles: limit={limit}, force={force}")
        
        # Find unprocessed articles
        query = db.query(ArticleModel)
        
        if not force:
            # Find articles without credibility score or sentiment
            query = query.filter(
                or_(
                    ArticleModel.credibility_score.is_(None),
                    ArticleModel.credibility_score == 0,
                    ArticleModel.sentiment.is_(None)
                )
            )
        
        # Limit results
        unprocessed_articles = query.limit(limit).all()
        
        if not unprocessed_articles:
            return {
                "status": "success",
                "message": "No unprocessed articles found",
                "processed": 0,
                "total": 0
            }
        
        logger.info(f"Found {len(unprocessed_articles)} unprocessed articles")
        
        # Convert to article dictionaries
        articles_to_process = []
        for db_article in unprocessed_articles:
            article_dict = {
                "id": db_article.id,
                "title": db_article.title,
                "source": db_article.source,
                "category": db_article.category,
                "content": db_article.content,
                "summary": db_article.summary or "",
                "image_url": db_article.image_url,
                "article_url": db_article.article_url,
                "published_at": db_article.published_at,
                "author": db_article.author
            }
            articles_to_process.append(article_dict)
        
        # Process articles in background
        if background_tasks:
            background_tasks.add_task(
                _process_articles_background,
                articles_to_process
            )
            return {
                "status": "processing",
                "message": f"Processing {len(articles_to_process)} articles in background",
                "queued": len(articles_to_process)
            }
        else:
            # Process synchronously
            results = await article_processor.process_batch(
                articles=articles_to_process,
                max_concurrent=5
            )
            
            return {
                "status": "success",
                "processed": results.get("successful", 0),
                "failed": results.get("failed", 0),
                "duplicates": results.get("duplicates", 0),
                "total": len(articles_to_process)
            }
        
    except Exception as e:
        logger.error(f"Error processing unprocessed articles: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process articles: {str(e)}"
        )


async def _process_articles_background(articles: List[Dict[str, Any]]):
    """Background task to process articles"""
    try:
        logger.info(f"Background processing {len(articles)} articles")
        results = await article_processor.process_batch(
            articles=articles,
            max_concurrent=5
        )
        logger.info(
            f"Background processing complete: "
            f"{results.get('successful', 0)} successful, "
            f"{results.get('failed', 0)} failed"
        )
    except Exception as e:
        logger.error(f"Error in background article processing: {e}", exc_info=True)


@router.post(
    "/process-article/{article_id}",
    summary="Process Single Article",
    description="""
    Process a single article through the complete analysis pipeline.
    
    This will run the article through all agents:
    - Credibility Analyzer
    - Sentiment Analyzer
    - Category Classifier
    - Breaking News Detector
    - Trend Analyzer
    
    **Path Parameters:**
    - `article_id`: Article ID to process
    
    **Response:**
    Returns processing result with analysis data.
    """,
)
async def process_single_article(
    article_id: str,
    db: Session = Depends(get_db_session)
):
    """
    Process a single article through the analysis pipeline
    """
    try:
        logger.info(f"Processing article: {article_id}")
        
        # Get article from database
        db_article = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
        
        if not db_article:
            raise HTTPException(
                status_code=404,
                detail=f"Article not found: {article_id}"
            )
        
        # Convert to article dictionary
        article_dict = {
            "id": db_article.id,
            "title": db_article.title,
            "source": db_article.source,
            "category": db_article.category,
            "content": db_article.content,
            "summary": db_article.summary or "",
            "image_url": db_article.image_url,
            "article_url": db_article.article_url,
            "published_at": db_article.published_at,
            "author": db_article.author
        }
        
        # Process article (skip duplicate check since it already exists)
        result = await article_processor.process_article(
            article=article_dict,
            article_id=article_id,
            skip_duplicate_check=True,
            skip_websocket=True
        )
        
        if result.get("success"):
            return {
                "status": "success",
                "article_id": article_id,
                "results": result.get("results", {}),
                "message": "Article processed successfully"
            }
        else:
            return {
                "status": "failed",
                "article_id": article_id,
                "error": result.get("error", "Unknown error"),
                "message": "Article processing failed"
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing article {article_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process article: {str(e)}"
        )


@router.get(
    "/unprocessed-count",
    summary="Get Unprocessed Articles Count",
    description="""
    Get count of articles that don't have credibility scores or sentiment analysis.
    """,
)
async def get_unprocessed_count(
    db: Session = Depends(get_db_session)
):
    """
    Get count of unprocessed articles
    """
    try:
        count = db.query(ArticleModel).filter(
            or_(
                ArticleModel.credibility_score.is_(None),
                ArticleModel.credibility_score == 0,
                ArticleModel.sentiment.is_(None)
            )
        ).count()
        
        total = db.query(ArticleModel).count()
        
        return {
            "unprocessed": count,
            "total": total,
            "processed": total - count,
            "percentage_processed": round((total - count) / total * 100, 2) if total > 0 else 0
        }
        
    except Exception as e:
        logger.error(f"Error getting unprocessed count: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get unprocessed count: {str(e)}"
        )


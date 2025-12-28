"""
Database Maintenance Tasks
Handles periodic database cleanup, archiving, and optimization

Phase 4.4: Database Maintenance Tasks Implementation
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta, timezone
from sqlalchemy import text, func
from app.database.connection import get_db
from app.database.models import (
    Article as ArticleModel,
    Verification as VerificationModel,
    VerificationFactor,
    VerificationSource,
    Trend as TrendModel
)
from app.utils.logger import get_logger

logger = get_logger("database_maintenance")

# Maintenance state
_maintenance_in_progress = False
_last_maintenance_time: Optional[datetime] = None
_maintenance_stats = {
    "total_runs": 0,
    "successful_runs": 0,
    "failed_runs": 0,
    "articles_archived": 0,
    "articles_deleted": 0,
    "verifications_cleaned": 0,
    "tables_optimized": 0,
    "errors": []
}


async def archive_old_articles(
    days_old: int = 90,
    archive_table: Optional[str] = None,
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Archive old articles (optional feature)
    
    Args:
        days_old: Archive articles older than this many days (default: 90)
        archive_table: Optional archive table name (if None, articles are deleted)
        dry_run: If True, only report what would be archived without actually doing it
    
    Returns:
        Dictionary with archive statistics
    """
    global _maintenance_stats
    
    logger.info(f"Starting article archiving (days_old={days_old}, archive_table={archive_table}, dry_run={dry_run})")
    
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)
        
        with get_db() as db:
            # Find articles older than cutoff_date
            # Exclude breaking news and trending articles from archiving
            old_articles = db.query(ArticleModel).filter(
                ArticleModel.created_at < cutoff_date,
                ArticleModel.is_breaking == False,
                ArticleModel.is_trending == False
            ).all()
            
            count = len(old_articles)
            logger.info(f"Found {count} articles to archive (older than {cutoff_date.isoformat()})")
            
            if dry_run:
                return {
                    "status": "dry_run",
                    "articles_found": count,
                    "cutoff_date": cutoff_date.isoformat(),
                    "message": f"Would archive {count} articles"
                }
            
            if archive_table:
                # Archive to separate table (if archive table exists)
                # For now, we'll just mark them or move to archive
                # This is a placeholder for future archive table implementation
                logger.info(f"Archiving to table: {archive_table} (not implemented yet)")
                archived_count = 0
            else:
                # Delete old articles (after archiving if needed)
                archived_count = 0
                for article in old_articles:
                    db.delete(article)
                    archived_count += 1
                
                db.commit()
                logger.info(f"Deleted {archived_count} old articles")
            
            _maintenance_stats["articles_archived"] += archived_count
            
            return {
                "status": "success",
                "articles_archived": archived_count,
                "articles_found": count,
                "cutoff_date": cutoff_date.isoformat()
            }
            
    except Exception as e:
        logger.error(f"Error archiving articles: {e}", exc_info=True)
        _maintenance_stats["errors"].append(f"Archive articles: {str(e)}")
        return {
            "status": "failed",
            "error": str(e)
        }


async def cleanup_old_verifications(
    days_old: int = 30,
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Clean up old verification records
    
    Args:
        days_old: Delete verification records older than this many days (default: 30)
        dry_run: If True, only report what would be deleted without actually doing it
    
    Returns:
        Dictionary with cleanup statistics
    """
    global _maintenance_stats
    
    logger.info(f"Starting verification cleanup (days_old={days_old}, dry_run={dry_run})")
    
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)
        
        with get_db() as db:
            # Find old verification records
            # Use raw SQL to avoid enum conversion issues with existing data
            try:
                old_verifications = db.query(VerificationModel).filter(
                    VerificationModel.created_at < cutoff_date
                ).all()
                count = len(old_verifications)
            except (LookupError, KeyError) as e:
                # Handle enum mismatch - use raw SQL query instead
                logger.warning(f"Enum conversion error, using raw SQL query: {e}")
                from sqlalchemy import text
                result = db.execute(
                    text("""
                        SELECT id FROM verifications 
                        WHERE created_at < :cutoff_date
                    """),
                    {"cutoff_date": cutoff_date}
                )
                verification_ids = [row[0] for row in result]
                # Delete directly using raw SQL to avoid enum issues
                if verification_ids:
                    db.execute(
                        text("DELETE FROM verifications WHERE id IN :ids"),
                        {"ids": tuple(verification_ids)}
                    )
                    db.commit()
                count = len(verification_ids)
                old_verifications = []
            
            logger.info(f"Found {count} verification records to delete (older than {cutoff_date.isoformat()})")
            
            if dry_run:
                return {
                    "status": "dry_run",
                    "verifications_found": count,
                    "cutoff_date": cutoff_date.isoformat(),
                    "message": f"Would delete {count} verification records"
                }
            
            # Delete old verifications (cascade will handle factors and sources)
            deleted_count = 0
            for verification in old_verifications:
                db.delete(verification)
                deleted_count += 1
            
            db.commit()
            logger.info(f"Deleted {deleted_count} old verification records")
            
            _maintenance_stats["verifications_cleaned"] += deleted_count
            
            return {
                "status": "success",
                "verifications_deleted": deleted_count,
                "verifications_found": count,
                "cutoff_date": cutoff_date.isoformat()
            }
            
    except Exception as e:
        logger.error(f"Error cleaning up verifications: {e}", exc_info=True)
        _maintenance_stats["errors"].append(f"Cleanup verifications: {str(e)}")
        return {
            "status": "failed",
            "error": str(e)
        }


async def optimize_database_tables(
    tables: Optional[List[str]] = None,
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Optimize database tables
    
    Args:
        tables: List of table names to optimize (None = all main tables)
        dry_run: If True, only report what would be optimized without actually doing it
    
    Returns:
        Dictionary with optimization statistics
    """
    global _maintenance_stats
    
    logger.info(f"Starting database optimization (tables={tables}, dry_run={dry_run})")
    
    # Default tables to optimize
    if tables is None:
        tables = [
            "articles",
            "verifications",
            "verification_factors",
            "verification_sources",
            "trends"
        ]
    
    try:
        with get_db() as db:
            optimized_tables = []
            errors = []
            
            for table_name in tables:
                try:
                    if dry_run:
                        logger.info(f"Would optimize table: {table_name}")
                        optimized_tables.append(table_name)
                    else:
                        # Run OPTIMIZE TABLE command
                        result = db.execute(text(f"OPTIMIZE TABLE {table_name}"))
                        db.commit()
                        logger.info(f"Optimized table: {table_name}")
                        optimized_tables.append(table_name)
                        _maintenance_stats["tables_optimized"] += 1
                        
                except Exception as e:
                    error_msg = f"Error optimizing table {table_name}: {str(e)}"
                    logger.warning(error_msg)
                    errors.append(error_msg)
            
            return {
                "status": "success" if not errors else "partial",
                "tables_optimized": len(optimized_tables),
                "tables": optimized_tables,
                "errors": errors,
                "dry_run": dry_run
            }
            
    except Exception as e:
        logger.error(f"Error optimizing database tables: {e}", exc_info=True)
        _maintenance_stats["errors"].append(f"Optimize tables: {str(e)}")
        return {
            "status": "failed",
            "error": str(e)
        }


async def cleanup_old_trends(
    days_old: int = 7,
    keep_hot_trends: bool = True,
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Clean up old trend records
    
    Args:
        days_old: Delete trend records older than this many days (default: 7)
        keep_hot_trends: If True, keep hot trends even if they're old
        dry_run: If True, only report what would be deleted without actually doing it
    
    Returns:
        Dictionary with cleanup statistics
    """
    global _maintenance_stats
    
    logger.info(f"Starting trend cleanup (days_old={days_old}, keep_hot_trends={keep_hot_trends}, dry_run={dry_run})")
    
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)
        
        with get_db() as db:
            # Build query
            # Use raw SQL to avoid enum conversion issues with existing data
            try:
                query = db.query(TrendModel).filter(
                    TrendModel.updated_at < cutoff_date
                )
                
                if keep_hot_trends:
                    query = query.filter(TrendModel.is_hot == False)
                
                old_trends = query.all()
                count = len(old_trends)
            except (LookupError, KeyError) as e:
                # Handle enum mismatch - use raw SQL query instead
                logger.warning(f"Enum conversion error, using raw SQL query: {e}")
                from sqlalchemy import text
                hot_filter = "AND is_hot = FALSE" if keep_hot_trends else ""
                result = db.execute(
                    text(f"""
                        SELECT id FROM trends 
                        WHERE updated_at < :cutoff_date {hot_filter}
                    """),
                    {"cutoff_date": cutoff_date}
                )
                trend_ids = [row[0] for row in result]
                # Delete directly using raw SQL to avoid enum issues
                if trend_ids:
                    db.execute(
                        text("DELETE FROM trends WHERE id IN :ids"),
                        {"ids": tuple(trend_ids)}
                    )
                    db.commit()
                count = len(trend_ids)
                old_trends = []
            
            logger.info(f"Found {count} trend records to delete (older than {cutoff_date.isoformat()})")
            
            if dry_run:
                return {
                    "status": "dry_run",
                    "trends_found": count,
                    "cutoff_date": cutoff_date.isoformat(),
                    "message": f"Would delete {count} trend records"
                }
            
            # Delete old trends
            if old_trends:
                deleted_count = 0
                for trend in old_trends:
                    db.delete(trend)
                    deleted_count += 1
                
                db.commit()
                logger.info(f"Deleted {deleted_count} old trend records")
            else:
                deleted_count = count  # Already deleted via raw SQL
            
            return {
                "status": "success",
                "trends_deleted": deleted_count,
                "trends_found": count,
                "cutoff_date": cutoff_date.isoformat()
            }
            
    except Exception as e:
        logger.error(f"Error cleaning up trends: {e}", exc_info=True)
        _maintenance_stats["errors"].append(f"Cleanup trends: {str(e)}")
        return {
            "status": "failed",
            "error": str(e)
        }


async def run_maintenance(
    archive_articles: bool = False,
    archive_days: int = 90,
    cleanup_verifications: bool = True,
    verification_days: int = 30,
    cleanup_trends: bool = True,
    trend_days: int = 7,
    optimize_tables: bool = True,
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Run complete database maintenance
    
    Args:
        archive_articles: Whether to archive old articles
        archive_days: Days threshold for article archiving
        cleanup_verifications: Whether to clean up old verifications
        verification_days: Days threshold for verification cleanup
        cleanup_trends: Whether to clean up old trends
        trend_days: Days threshold for trend cleanup
        optimize_tables: Whether to optimize database tables
        dry_run: If True, only report what would be done without actually doing it
    
    Returns:
        Dictionary with maintenance results
    """
    global _maintenance_in_progress, _last_maintenance_time, _maintenance_stats
    
    # Prevent concurrent maintenance
    if _maintenance_in_progress:
        logger.warning("Database maintenance already in progress, skipping this run")
        return {"status": "skipped", "reason": "already_in_progress"}
    
    _maintenance_in_progress = True
    _last_maintenance_time = datetime.now(timezone.utc)
    _maintenance_stats["total_runs"] += 1
    
    start_time = datetime.now(timezone.utc)
    logger.info("=" * 80)
    logger.info("Starting database maintenance")
    logger.info(f"Archive articles: {archive_articles} ({archive_days} days)")
    logger.info(f"Cleanup verifications: {cleanup_verifications} ({verification_days} days)")
    logger.info(f"Cleanup trends: {cleanup_trends} ({trend_days} days)")
    logger.info(f"Optimize tables: {optimize_tables}")
    logger.info(f"Dry run: {dry_run}")
    logger.info("=" * 80)
    
    results = {
        "status": "success",
        "start_time": start_time.isoformat(),
        "dry_run": dry_run,
        "tasks": {}
    }
    
    try:
        # Task 1: Archive old articles (optional)
        if archive_articles:
            archive_result = await archive_old_articles(
                days_old=archive_days,
                dry_run=dry_run
            )
            results["tasks"]["archive_articles"] = archive_result
        
        # Task 2: Clean up old verifications
        if cleanup_verifications:
            verification_result = await cleanup_old_verifications(
                days_old=verification_days,
                dry_run=dry_run
            )
            results["tasks"]["cleanup_verifications"] = verification_result
        
        # Task 3: Clean up old trends
        if cleanup_trends:
            trend_result = await cleanup_old_trends(
                days_old=trend_days,
                dry_run=dry_run
            )
            results["tasks"]["cleanup_trends"] = trend_result
        
        # Task 4: Optimize tables
        if optimize_tables:
            optimize_result = await optimize_database_tables(
                dry_run=dry_run
            )
            results["tasks"]["optimize_tables"] = optimize_result
        
        end_time = datetime.now(timezone.utc)
        duration = (end_time - start_time).total_seconds()
        
        results["end_time"] = end_time.isoformat()
        results["duration_seconds"] = duration
        
        # Check if any tasks failed
        failed_tasks = [
            name for name, task_result in results["tasks"].items()
            if task_result.get("status") == "failed"
        ]
        
        if failed_tasks:
            results["status"] = "partial"
            results["failed_tasks"] = failed_tasks
        else:
            _maintenance_stats["successful_runs"] += 1
        
        logger.info("=" * 80)
        logger.info("✅ Database maintenance completed")
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info(f"Status: {results['status']}")
        logger.info("=" * 80)
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Database maintenance failed: {e}", exc_info=True)
        _maintenance_stats["failed_runs"] += 1
        _maintenance_stats["errors"].append(str(e))
        
        results["status"] = "failed"
        results["error"] = str(e)
        return results
    
    finally:
        _maintenance_in_progress = False


def get_maintenance_stats() -> Dict[str, Any]:
    """
    Get maintenance statistics
    
    Returns:
        Dictionary with maintenance statistics
    """
    return {
        "last_maintenance_time": _last_maintenance_time.isoformat() if _last_maintenance_time else None,
        "maintenance_in_progress": _maintenance_in_progress,
        "stats": _maintenance_stats.copy()
    }


"""
Environment Variable Validator
Validates all required environment variables and provides helpful error messages
"""

from typing import List, Dict, Tuple, Optional
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("env_validator")


class EnvironmentValidator:
    """Validates environment variables"""
    
    # Required variables by phase
    REQUIRED_VARS = {
        "phase_1.1": [
            "SERVER_HOST",
            "SERVER_PORT",
            "ENVIRONMENT",
        ],
        "phase_1.2": [
            "MYSQL_HOST",
            "MYSQL_PORT",
            "MYSQL_USER",
            "MYSQL_PASSWORD",
            "MYSQL_DATABASE",
        ],
        "phase_1.3": [
            "PINECONE_API_KEY",
        ],
        "phase_1.4": [
            "GROQ_API_KEY",
        ],
        "phase_2": [
            "SERP_API_KEY",
        ],
    }
    
    # Optional but recommended variables
    RECOMMENDED_VARS = {
        "PINECONE_ENVIRONMENT",
        "PINECONE_INDEX_NAME",
        "GROQ_BASE_URL",
        "GROQ_DEFAULT_MODEL",
        "LOG_LEVEL",
    }
    
    @staticmethod
    def validate_all(phase: str = "phase_1.5") -> Tuple[bool, List[str], List[str]]:
        """
        Validate all environment variables for a given phase
        
        Args:
            phase: Phase to validate (e.g., "phase_1.5")
        
        Returns:
            Tuple of (is_valid, missing_vars, warnings)
        """
        missing_vars = []
        warnings = []
        
        # Collect all required vars up to the specified phase
        required_vars = []
        phase_order = ["phase_1.1", "phase_1.2", "phase_1.3", "phase_1.4", "phase_1.5", "phase_2"]
        
        # Phase 1.5 includes all Phase 1.4 requirements
        if phase == "phase_1.5":
            phase = "phase_1.4"
        
        for p in phase_order:
            if p in EnvironmentValidator.REQUIRED_VARS:
                required_vars.extend(EnvironmentValidator.REQUIRED_VARS[p])
                if p == phase:
                    break
        
        # Check required variables
        for var in required_vars:
            value = getattr(settings, var.lower(), None)
            if not value or value == "" or value == f"your_{var.lower()}_here":
                missing_vars.append(var)
        
        # Check recommended variables
        for var in EnvironmentValidator.RECOMMENDED_VARS:
            value = getattr(settings, var.lower(), None)
            if not value or value == "" or value == f"your_{var.lower()}_here":
                warnings.append(f"{var} is not set (optional but recommended)")
        
        # Validate specific values
        warnings.extend(EnvironmentValidator._validate_values())
        
        is_valid = len(missing_vars) == 0
        
        return is_valid, missing_vars, warnings
    
    @staticmethod
    def _validate_values() -> List[str]:
        """Validate specific value formats"""
        warnings = []
        
        # Validate port numbers
        if settings.server_port < 1 or settings.server_port > 65535:
            warnings.append(f"SERVER_PORT ({settings.server_port}) is not a valid port number")
        
        if settings.mysql_port < 1 or settings.mysql_port > 65535:
            warnings.append(f"MYSQL_PORT ({settings.mysql_port}) is not a valid port number")
        
        # Validate environment
        if settings.environment not in ["development", "staging", "production"]:
            warnings.append(f"ENVIRONMENT ({settings.environment}) should be development, staging, or production")
        
        # Validate log level
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if settings.log_level.upper() not in valid_log_levels:
            warnings.append(f"LOG_LEVEL ({settings.log_level}) should be one of {valid_log_levels}")
        
        # Validate Pinecone dimension
        if settings.pinecone_dimension not in [384, 768, 1536]:
            warnings.append(f"PINECONE_DIMENSION ({settings.pinecone_dimension}) should be 384, 768, or 1536")
        
        # Validate API key formats (basic checks)
        if settings.pinecone_api_key and not settings.pinecone_api_key.startswith("pc-"):
            warnings.append("PINECONE_API_KEY format may be incorrect (should start with 'pc-')")
        
        if settings.groq_api_key and len(settings.groq_api_key) < 20:
            warnings.append("GROQ_API_KEY format may be incorrect (should be a valid Groq API key)")
        
        if settings.serp_api_key and len(settings.serp_api_key) < 20:
            warnings.append("SERP_API_KEY format may be incorrect (should be a valid Serp API key)")
        
        return warnings
    
    @staticmethod
    def get_validation_report(phase: str = "phase_1.5") -> str:
        """
        Get a formatted validation report
        
        Args:
            phase: Phase to validate
        
        Returns:
            Formatted report string
        """
        is_valid, missing_vars, warnings = EnvironmentValidator.validate_all(phase)
        
        report = []
        report.append("=" * 60)
        report.append("Environment Variable Validation Report")
        report.append("=" * 60)
        report.append("")
        
        if is_valid:
            report.append("[OK] All required environment variables are set!")
        else:
            report.append("[ERROR] Missing required environment variables:")
            for var in missing_vars:
                report.append(f"   - {var}")
        
        if warnings:
            report.append("")
            report.append("[WARNING] Warnings:")
            for warning in warnings:
                report.append(f"   - {warning}")
        
        report.append("")
        report.append("=" * 60)
        
        return "\n".join(report)
    
    @staticmethod
    def print_validation_report(phase: str = "phase_1.5"):
        """Print validation report to console"""
        report = EnvironmentValidator.get_validation_report(phase)
        print(report)
        logger.info("Environment validation completed")


def validate_environment(phase: str = "phase_1.5") -> bool:
    """
    Validate environment variables and return True if valid
    
    Args:
        phase: Phase to validate
    
    Returns:
        True if valid, False otherwise
    """
    is_valid, missing_vars, warnings = EnvironmentValidator.validate_all(phase)
    
    if not is_valid:
        logger.error("Environment validation failed")
        logger.error(f"Missing variables: {', '.join(missing_vars)}")
        for var in missing_vars:
            logger.error(f"  - Set {var} in your .env file")
    
    if warnings:
        for warning in warnings:
            logger.warning(warning)
    
    return is_valid


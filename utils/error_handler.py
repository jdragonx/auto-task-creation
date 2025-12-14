"""Error handling utilities for the API."""

from typing import Dict, Any, Optional, Tuple
from schemas import ErrorDetail, ErrorResponse
from exceptions import (
    TranscriptValidationError,
    LLMServiceError,
    LLMAPIKeyError,
    LLMRateLimitError,
    LLMTimeoutError,
    AirtableConfigurationError,
    AirtableAPIError,
    AirtableAuthenticationError,
    AirtableRateLimitError,
    AirtableTableNotFoundError,
    AirtableFieldError,
    TaskCreationError,
    PartialTaskCreationError
)
from fastapi import status
from datetime import datetime


def get_error_response(exception: Exception, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR) -> Tuple[ErrorResponse, int]:
    """
    Convert an exception to a standardized error response.
    
    Args:
        exception: The exception to convert
        status_code: HTTP status code (will be overridden for known exceptions)
        
    Returns:
        ErrorResponse with standardized error information
    """
    error_type = type(exception).__name__
    error_code = "UNKNOWN_ERROR"
    http_status = status_code
    details: Optional[Dict[str, Any]] = None
    
    # Map exceptions to error codes and HTTP status
    if isinstance(exception, TranscriptValidationError):
        error_code = "TRANSCRIPT_VALIDATION_ERROR"
        http_status = status.HTTP_400_BAD_REQUEST
        details = {"field": "transcript"}
    elif isinstance(exception, LLMAPIKeyError):
        error_code = "LLM_API_KEY_ERROR"
        http_status = status.HTTP_401_UNAUTHORIZED
        details = {"service": "openai", "check": "OPENAI_API_KEY environment variable"}
    elif isinstance(exception, LLMRateLimitError):
        error_code = "LLM_RATE_LIMIT_ERROR"
        http_status = status.HTTP_429_TOO_MANY_REQUESTS
        details = {"service": "openai", "retry_after": "Wait before retrying"}
    elif isinstance(exception, LLMTimeoutError):
        error_code = "LLM_TIMEOUT_ERROR"
        http_status = status.HTTP_504_GATEWAY_TIMEOUT
        details = {"service": "openai", "suggestion": "Retry the request"}
    elif isinstance(exception, LLMServiceError):
        error_code = "LLM_SERVICE_ERROR"
        http_status = status.HTTP_502_BAD_GATEWAY
        details = {"service": "openai"}
    elif isinstance(exception, AirtableConfigurationError):
        error_code = "AIRTABLE_CONFIG_ERROR"
        http_status = status.HTTP_500_INTERNAL_SERVER_ERROR
        details = {
            "check": [
                "AIRTABLE_API_KEY environment variable",
                "AIRTABLE_BASE_ID environment variable",
                "AIRTABLE_TABLE_NAME environment variable"
            ]
        }
    elif isinstance(exception, AirtableAuthenticationError):
        error_code = "AIRTABLE_AUTH_ERROR"
        http_status = status.HTTP_401_UNAUTHORIZED
        details = {"service": "airtable", "check": "API key validity"}
    elif isinstance(exception, AirtableRateLimitError):
        error_code = "AIRTABLE_RATE_LIMIT_ERROR"
        http_status = status.HTTP_429_TOO_MANY_REQUESTS
        details = {"service": "airtable", "retry_after": "Wait before retrying"}
    elif isinstance(exception, AirtableTableNotFoundError):
        error_code = "AIRTABLE_TABLE_NOT_FOUND"
        http_status = status.HTTP_404_NOT_FOUND
        details = {"service": "airtable", "check": "Table name in Airtable base"}
    elif isinstance(exception, AirtableFieldError):
        error_code = "AIRTABLE_FIELD_ERROR"
        http_status = status.HTTP_400_BAD_REQUEST
        details = {"service": "airtable", "check": "Field names in Airtable table"}
    elif isinstance(exception, AirtableAPIError):
        error_code = "AIRTABLE_API_ERROR"
        http_status = status.HTTP_502_BAD_GATEWAY
        details = {"service": "airtable"}
    elif isinstance(exception, TaskCreationError):
        error_code = "TASK_CREATION_ERROR"
        http_status = status.HTTP_500_INTERNAL_SERVER_ERROR
    elif isinstance(exception, PartialTaskCreationError):
        error_code = "PARTIAL_TASK_CREATION_ERROR"
        http_status = status.HTTP_207_MULTI_STATUS  # Multi-status for partial success
    
    return (
        ErrorResponse(
            success=False,
            error_code=error_code,
            error_type=error_type,
            message=str(exception),
            details=details,
            timestamp=datetime.utcnow().isoformat()
        ),
        http_status
    )


def create_error_detail(error_type: str, error_code: str, message: str, field: Optional[str] = None, details: Optional[Dict[str, Any]] = None) -> ErrorDetail:
    """Create an ErrorDetail object."""
    return ErrorDetail(
        error_code=error_code,
        error_type=error_type,
        message=message,
        field=field,
        details=details
    )


def exception_to_error_detail(exception: Exception, field: Optional[str] = None) -> ErrorDetail:
    """
    Convert an exception to an ErrorDetail object.
    
    Args:
        exception: The exception to convert
        field: Optional field name where the error occurred
        
    Returns:
        ErrorDetail with standardized error information
    """
    error_type = type(exception).__name__
    error_code = "UNKNOWN_ERROR"
    details: Optional[Dict[str, Any]] = None
    
    # Map exceptions to error codes
    if isinstance(exception, TranscriptValidationError):
        error_code = "TRANSCRIPT_VALIDATION_ERROR"
        details = {"field": "transcript"}
    elif isinstance(exception, LLMAPIKeyError):
        error_code = "LLM_API_KEY_ERROR"
        details = {"service": "openai", "check": "OPENAI_API_KEY environment variable"}
    elif isinstance(exception, LLMRateLimitError):
        error_code = "LLM_RATE_LIMIT_ERROR"
        details = {"service": "openai", "retry_after": "Wait before retrying"}
    elif isinstance(exception, LLMTimeoutError):
        error_code = "LLM_TIMEOUT_ERROR"
        details = {"service": "openai", "suggestion": "Retry the request"}
    elif isinstance(exception, LLMServiceError):
        error_code = "LLM_SERVICE_ERROR"
        details = {"service": "openai"}
    elif isinstance(exception, AirtableConfigurationError):
        error_code = "AIRTABLE_CONFIG_ERROR"
        details = {
            "check": [
                "AIRTABLE_API_KEY environment variable",
                "AIRTABLE_BASE_ID environment variable",
                "AIRTABLE_TABLE_NAME environment variable"
            ]
        }
    elif isinstance(exception, AirtableAuthenticationError):
        error_code = "AIRTABLE_AUTH_ERROR"
        details = {"service": "airtable", "check": "API key validity"}
    elif isinstance(exception, AirtableRateLimitError):
        error_code = "AIRTABLE_RATE_LIMIT_ERROR"
        details = {"service": "airtable", "retry_after": "Wait before retrying"}
    elif isinstance(exception, AirtableTableNotFoundError):
        error_code = "AIRTABLE_TABLE_NOT_FOUND"
        details = {"service": "airtable", "check": "Table name in Airtable base"}
    elif isinstance(exception, AirtableFieldError):
        error_code = "AIRTABLE_FIELD_ERROR"
        details = {"service": "airtable", "check": "Field names in Airtable table"}
    elif isinstance(exception, AirtableAPIError):
        error_code = "AIRTABLE_API_ERROR"
        details = {"service": "airtable"}
    elif isinstance(exception, TaskCreationError):
        error_code = "TASK_CREATION_ERROR"
    elif isinstance(exception, PartialTaskCreationError):
        error_code = "PARTIAL_TASK_CREATION_ERROR"
    
    return ErrorDetail(
        error_code=error_code,
        error_type=error_type,
        message=str(exception),
        field=field,
        details=details
    )


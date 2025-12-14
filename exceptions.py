"""Custom exceptions for the action items extraction service."""


class ActionItemExtractionError(Exception):
    """Base exception for action item extraction errors."""
    pass


class TranscriptValidationError(ActionItemExtractionError):
    """Raised when transcript validation fails."""
    pass


class LLMServiceError(ActionItemExtractionError):
    """Raised when LLM service fails."""
    pass


class LLMAPIKeyError(LLMServiceError):
    """Raised when LLM API key is missing or invalid."""
    pass


class LLMRateLimitError(LLMServiceError):
    """Raised when LLM API rate limit is exceeded."""
    pass


class LLMTimeoutError(LLMServiceError):
    """Raised when LLM API request times out."""
    pass


class AirtableConfigurationError(Exception):
    """Raised when Airtable configuration is invalid."""
    pass


class AirtableAPIError(Exception):
    """Raised when Airtable API call fails."""
    pass


class AirtableAuthenticationError(AirtableAPIError):
    """Raised when Airtable authentication fails."""
    pass


class AirtableRateLimitError(AirtableAPIError):
    """Raised when Airtable API rate limit is exceeded."""
    pass


class AirtableTableNotFoundError(AirtableAPIError):
    """Raised when Airtable table is not found."""
    pass


class AirtableFieldError(AirtableAPIError):
    """Raised when Airtable field validation fails."""
    pass


class TaskCreationError(Exception):
    """Raised when task creation fails."""
    pass


class PartialTaskCreationError(TaskCreationError):
    """Raised when some tasks are created but others fail."""
    pass



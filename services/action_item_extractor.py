"""Service for extracting action items from transcripts using BAML."""

import os
from baml_client import b
from baml_client.types import ActionItemsResult
from typing import Optional
from exceptions import (
    TranscriptValidationError,
    LLMServiceError,
    LLMAPIKeyError,
    LLMRateLimitError,
    LLMTimeoutError
)
import logging

logger = logging.getLogger(__name__)


class ActionItemExtractorService:
    """Service for extracting action items from meeting transcripts."""

    @staticmethod
    def _validate_transcript(transcript: str) -> None:
        """Validate transcript before processing."""
        if not transcript:
            raise TranscriptValidationError("Transcript is empty or None")
        
        if not isinstance(transcript, str):
            raise TranscriptValidationError(f"Transcript must be a string, got {type(transcript)}")
        
        if len(transcript.strip()) < 10:
            raise TranscriptValidationError("Transcript is too short (minimum 10 characters)")
        
        if len(transcript) > 100000:  # 100KB limit
            raise TranscriptValidationError(f"Transcript is too long ({len(transcript)} characters, max 100000)")

    @staticmethod
    def _check_api_key() -> None:
        """Check if OpenAI API key is configured."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise LLMAPIKeyError("OPENAI_API_KEY environment variable is not set")
        if not api_key.startswith("sk-"):
            raise LLMAPIKeyError("OPENAI_API_KEY appears to be invalid (should start with 'sk-')")

    @staticmethod
    def extract_action_items(transcript: str) -> ActionItemsResult:
        """
        Extract action items from a meeting transcript.
        
        Args:
            transcript: The meeting transcript text
            
        Returns:
            ActionItemsResult containing extracted action items, meeting date, and participants
            
        Raises:
            TranscriptValidationError: If transcript validation fails
            LLMAPIKeyError: If API key is missing or invalid
            LLMRateLimitError: If rate limit is exceeded
            LLMTimeoutError: If request times out
            LLMServiceError: For other LLM service errors
        """
        # Validate transcript
        ActionItemExtractorService._validate_transcript(transcript)
        
        # Check API key
        ActionItemExtractorService._check_api_key()
        
        try:
            result = b.ExtractActionItems(transcript)
            
            # Validate result
            if result is None:
                raise LLMServiceError("LLM returned None result")
            
            return result
            
        except KeyError as e:
            if "OPENAI_API_KEY" in str(e) or "api_key" in str(e).lower():
                raise LLMAPIKeyError(f"API key configuration error: {str(e)}") from e
            raise LLMServiceError(f"Configuration error: {str(e)}") from e
        except TimeoutError as e:
            raise LLMTimeoutError(f"Request timed out: {str(e)}") from e
        except Exception as e:
            error_msg = str(e).lower()
            
            # Check for rate limit errors
            if "rate limit" in error_msg or "429" in error_msg or "quota" in error_msg:
                raise LLMRateLimitError(f"Rate limit exceeded: {str(e)}") from e
            
            # Check for authentication errors
            if "unauthorized" in error_msg or "401" in error_msg or "invalid api key" in error_msg:
                raise LLMAPIKeyError(f"Invalid API key: {str(e)}") from e
            
            # Check for timeout errors
            if "timeout" in error_msg or "timed out" in error_msg:
                raise LLMTimeoutError(f"Request timed out: {str(e)}") from e
            
            # Generic LLM error
            raise LLMServiceError(f"LLM service error: {str(e)}") from e


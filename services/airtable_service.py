"""Service for interacting with Airtable CRM."""

from typing import List, Dict, Any, Optional, Tuple
from pyairtable import Table
from pyairtable.api import Api
from config import AirtableConfig
from baml_client.types import ActionItem, ActionItemsResult
from exceptions import (
    AirtableConfigurationError,
    AirtableAPIError,
    AirtableAuthenticationError,
    AirtableRateLimitError,
    AirtableTableNotFoundError,
    AirtableFieldError,
    TaskCreationError,
    PartialTaskCreationError
)
from utils.urgency_calculator import calculate_urgency_score
import logging
from datetime import datetime
import re
import requests

logger = logging.getLogger(__name__)


def parse_date_to_iso(date_str: Optional[str]) -> Optional[str]:
    """
    Parse a date string to ISO 8601 format (YYYY-MM-DD) for Airtable.
    
    Args:
        date_str: Date string in various formats
        
    Returns:
        ISO 8601 formatted date string (YYYY-MM-DD) or None if parsing fails
    """
    if not date_str:
        return None
    
    # If already in YYYY-MM-DD format, return as-is
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
        return date_str
    
    # Try to parse common date formats
    date_formats = [
        '%Y-%m-%d',           # ISO format
        '%m/%d/%Y',           # US format
        '%d/%m/%Y',           # European format
        '%B %d, %Y',          # November 15, 2024
        '%b %d, %Y',          # Nov 15, 2024
        '%Y-%m-%d %H:%M:%S',  # With time
        '%m-%d-%Y',           # 11-15-2024
    ]
    
    for fmt in date_formats:
        try:
            parsed_date = datetime.strptime(date_str.strip(), fmt)
            return parsed_date.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    # If all parsing fails, log warning and return None
    logger.warning(f"Could not parse date format: {date_str}. Expected YYYY-MM-DD format.")
    return None


class AirtableService:
    """Service for creating and managing tasks in Airtable."""
    
    def __init__(self):
        """Initialize Airtable service with configuration."""
        try:
            api_key = AirtableConfig.get_api_key()
            base_id = AirtableConfig.get_base_id()
            table_name = AirtableConfig.get_table_name()
            
            # Validate API key format
            if not api_key or not api_key.startswith("pat"):
                raise AirtableConfigurationError(
                    "Invalid Airtable API key format. API key should start with 'pat'"
                )
            
            # Validate base ID format
            if not base_id or not base_id.startswith("app"):
                raise AirtableConfigurationError(
                    "Invalid Airtable Base ID format. Base ID should start with 'app'"
                )
            
            self.api_key = api_key
            self.base_id = base_id
            self.table_name = table_name
            
            self.table = Table(api_key, base_id, table_name)
            logger.info(f"Initialized Airtable connection to table: {table_name}")
        except ValueError as e:
            logger.error(f"Failed to initialize Airtable: {e}")
            raise AirtableConfigurationError(f"Configuration error: {str(e)}") from e
        except Exception as e:
            logger.error(f"Failed to initialize Airtable: {e}")
            raise AirtableConfigurationError(f"Failed to initialize Airtable: {str(e)}") from e
    
    def _format_action_item(self, item: ActionItem, meeting_date: Optional[str] = None, participants: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Format an ActionItem for Airtable.
        
        Args:
            item: The action item to format
            meeting_date: Optional meeting date
            participants: Optional list of participants
            
        Returns:
            Dictionary with Airtable field names and values
        """
        # Format priority (ensure it's a string)
        priority = str(item.priority) if item.priority else "medium"
        
        # Get confidence score (default to medium if not present)
        confidence_score = str(getattr(item, 'confidence_score', 'medium'))
        
        # Calculate urgency score (Python-specific calculation)
        urgency_score = calculate_urgency_score(
            deadline=item.deadline,
            priority=priority,
            confidence_score=confidence_score,
            meeting_date=meeting_date
        )
        
        # Build the record
        record = {
            "Description": item.description,
            "Priority": priority,
            "Status": "todo",  # Default status for new tasks
            "Confidence Score": confidence_score,  # AI confidence in extraction
            "Urgency Score": urgency_score,  # Calculated urgency (0-100) - Python-specific
        }
        
        # Add optional fields if they exist
        if item.assignee:
            record["Assignee"] = item.assignee
        
        if item.deadline:
            # Parse and format deadline to ISO 8601 (YYYY-MM-DD) for Airtable
            parsed_deadline = parse_date_to_iso(item.deadline)
            if parsed_deadline:
                record["Deadline"] = parsed_deadline
            else:
                logger.warning(f"Could not parse deadline '{item.deadline}' for task: {item.description[:50]}")
        
        if item.category:
            record["Category"] = item.category
        
        if meeting_date:
            # Parse and format meeting date to ISO 8601 (YYYY-MM-DD) for Airtable
            parsed_meeting_date = parse_date_to_iso(meeting_date)
            if parsed_meeting_date:
                record["Meeting Date"] = parsed_meeting_date
        
        if participants:
            record["Participants"] = ", ".join(participants)
        
        return record
    
    def _handle_airtable_error(self, error: Exception, context: str = "") -> None:
        """Handle Airtable API errors and raise appropriate custom exceptions."""
        error_msg = str(error).lower()
        error_str = str(error)
        
        # Check for authentication errors
        if "401" in error_str or "unauthorized" in error_msg or "invalid api key" in error_msg:
            raise AirtableAuthenticationError(
                f"Airtable authentication failed: {error_str}. Check your API key."
            ) from error
        
        # Check for rate limit errors
        if "429" in error_str or "rate limit" in error_msg or "too many requests" in error_msg:
            raise AirtableRateLimitError(
                f"Airtable rate limit exceeded: {error_str}. Please wait before retrying."
            ) from error
        
        # Check for table not found errors
        if "404" in error_str or "not found" in error_msg or "table" in error_msg and "does not exist" in error_msg:
            raise AirtableTableNotFoundError(
                f"Airtable table not found: {error_str}. Check table name: {self.table_name}"
            ) from error
        
        # Check for field errors
        if "field" in error_msg and ("invalid" in error_msg or "does not exist" in error_msg or "unknown" in error_msg):
            raise AirtableFieldError(
                f"Airtable field error: {error_str}. Check field names in your Airtable table."
            ) from error
        
        # Generic API error
        raise AirtableAPIError(f"Airtable API error: {error_str}") from error

    def create_task(self, item: ActionItem, meeting_date: Optional[str] = None, participants: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Create a single task in Airtable.
        
        Args:
            item: The action item to create
            meeting_date: Optional meeting date
            participants: Optional list of participants
            
        Returns:
            Created record from Airtable
            
        Raises:
            AirtableAuthenticationError: If authentication fails
            AirtableRateLimitError: If rate limit is exceeded
            AirtableTableNotFoundError: If table doesn't exist
            AirtableFieldError: If field validation fails
            AirtableAPIError: For other Airtable API errors
        """
        try:
            record_data = self._format_action_item(item, meeting_date, participants)
            record = self.table.create(record_data)
            logger.info(f"Created task in Airtable: {item.description[:50]}...")
            return record
        except (AirtableAuthenticationError, AirtableRateLimitError, AirtableTableNotFoundError, AirtableFieldError, AirtableAPIError):
            # Re-raise custom exceptions
            raise
        except requests.exceptions.RequestException as e:
            # Handle network/HTTP errors
            if "401" in str(e) or "403" in str(e):
                raise AirtableAuthenticationError(f"Authentication failed: {str(e)}") from e
            if "429" in str(e):
                raise AirtableRateLimitError(f"Rate limit exceeded: {str(e)}") from e
            raise AirtableAPIError(f"Network error: {str(e)}") from e
        except Exception as e:
            self._handle_airtable_error(e, f"Creating task: {item.description[:50]}")
    
    def create_tasks_from_result(self, result: ActionItemsResult) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Create multiple tasks in Airtable from an ActionItemsResult.
        
        Args:
            result: The result containing action items to create
            
        Returns:
            Tuple of (created_records, errors) where errors is a list of error dicts
            
        Raises:
            AirtableAuthenticationError: If authentication fails (all tasks fail)
            AirtableRateLimitError: If rate limit is exceeded (all tasks fail)
            AirtableTableNotFoundError: If table doesn't exist (all tasks fail)
            PartialTaskCreationError: If some tasks fail but others succeed
        """
        created_records = []
        errors = []
        
        for i, item in enumerate(result.action_items):
            try:
                record = self.create_task(
                    item,
                    meeting_date=result.meeting_date,
                    participants=result.participants
                )
                created_records.append(record)
            except (AirtableAuthenticationError, AirtableRateLimitError, AirtableTableNotFoundError) as e:
                # These errors affect all tasks, so re-raise immediately
                raise
            except (AirtableFieldError, AirtableAPIError) as e:
                # Field/API errors for individual tasks
                errors.append({
                    "item_index": i,
                    "description": item.description[:100],
                    "error_type": type(e).__name__,
                    "error_code": getattr(e, 'error_code', 'AIRTABLE_ERROR'),
                    "message": str(e)
                })
                logger.error(f"Error creating task {i}: {e}")
            except Exception as e:
                errors.append({
                    "item_index": i,
                    "description": item.description[:100],
                    "error_type": "UnknownError",
                    "error_code": "UNKNOWN_ERROR",
                    "message": str(e)
                })
                logger.error(f"Unexpected error creating task {i}: {e}")
        
        # Always return records and errors, don't raise exceptions for partial failures
        # The caller can decide how to handle partial failures
        if errors and not created_records:
            # If all tasks failed, raise an error (this is a complete failure)
            error_summary = "; ".join([e["message"] for e in errors[:3]])
            raise TaskCreationError(
                f"All {len(errors)} tasks failed to create. First errors: {error_summary}"
            )
        
        # Return records and errors (even if some failed)
        return created_records, errors


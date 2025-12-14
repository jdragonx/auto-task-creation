"""API routes for the action items extraction service."""

from fastapi import APIRouter, status
from schemas import (
    TranscriptRequest, 
    ExtractActionItemsResponse,
    ExtractAndCreateTasksResponse,
    AirtableTaskResponse,
    ErrorDetail
)
from services.action_item_extractor import ActionItemExtractorService
from services.airtable_service import AirtableService
from utils.error_handler import create_error_detail, exception_to_error_detail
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
import logging
import traceback

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["action-items"])

extractor_service = ActionItemExtractorService()


@router.post(
    "/extract-action-items",
    response_model=ExtractActionItemsResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract action items from a meeting transcript",
    description="Extracts action items, deadlines, assignees, priorities, and categories from a meeting transcript using AI.",
    responses={
        200: {"description": "Response with extracted action items or errors"}
    }
)
async def extract_action_items(request: TranscriptRequest) -> ExtractActionItemsResponse:
    """
    Extract action items from a meeting transcript.
    
    Args:
        request: TranscriptRequest containing the meeting transcript
        
    Returns:
        ExtractActionItemsResponse with success status, extracted action items, meeting date, participants, and any errors/warnings
    """
    logger.info(f"Starting action items extraction. Transcript length: {len(request.transcript)} characters")
    
    try:
        # Extract action items using the service
        result = extractor_service.extract_action_items(request.transcript)
        
        # Validate result
        if not result:
            logger.error("LLM returned empty result")
            return ExtractActionItemsResponse(
                success=False,
                action_items=[],
                meeting_date=None,
                participants=[],
                errors=[exception_to_error_detail(
                    Exception("LLM returned empty result"),
                    field="transcript"
                )],
                warnings=None
            )
        
        # Convert BAML result to API response model
        response = ExtractActionItemsResponse.from_baml_result(result)
        logger.info(f"Successfully extracted {len(response.action_items)} action items")
        return response
        
    except (TranscriptValidationError, LLMAPIKeyError, LLMRateLimitError, LLMTimeoutError, LLMServiceError) as e:
        logger.error(f"Error extracting action items: {type(e).__name__} - {str(e)}", exc_info=True)
        return ExtractActionItemsResponse(
            success=False,
            action_items=[],
            meeting_date=None,
            participants=[],
            errors=[exception_to_error_detail(e, field="transcript")],
            warnings=None
        )
    except Exception as e:
        logger.error(f"Unexpected error in extract_action_items: {type(e).__name__} - {str(e)}", exc_info=True)
        logger.error(f"Traceback: {traceback.format_exc()}")
        return ExtractActionItemsResponse(
            success=False,
            action_items=[],
            meeting_date=None,
            participants=[],
            errors=[exception_to_error_detail(e, field="transcript")],
            warnings=None
        )


@router.post(
    "/extract-and-create-tasks",
    response_model=ExtractAndCreateTasksResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract action items and create tasks in Airtable",
    description="Extracts action items from a meeting transcript and automatically creates tasks in Airtable.",
    responses={
        200: {"description": "Response with extracted items, created tasks, and any errors/warnings"}
    }
)
async def extract_and_create_tasks(
    request: TranscriptRequest
) -> ExtractAndCreateTasksResponse:
    """
    Extract action items from a meeting transcript and create tasks in Airtable.
    
    This endpoint:
    1. Extracts action items from the transcript using AI
    2. Creates corresponding tasks in Airtable CRM
    3. Returns the extracted items and created task records with detailed error information
    
    Args:
        request: TranscriptRequest containing the meeting transcript
        
    Returns:
        ExtractAndCreateTasksResponse with success status, extracted items, created tasks, and any errors/warnings
    """
    logger.info(f"Starting extract and create tasks. Transcript length: {len(request.transcript)} characters")
    
    try:
        # Step 1: Extract action items from transcript
        result = None
        extraction_errors = []
        
        try:
            logger.info("Step 1: Extracting action items from transcript")
            result = extractor_service.extract_action_items(request.transcript)
            logger.info(f"Successfully extracted {len(result.action_items) if result else 0} action items")
        except (TranscriptValidationError, LLMAPIKeyError, LLMRateLimitError, LLMTimeoutError, LLMServiceError) as e:
            logger.error(f"Error extracting action items: {type(e).__name__} - {str(e)}", exc_info=True)
            extraction_errors.append(exception_to_error_detail(e, field="transcript"))
        except Exception as e:
            logger.error(f"Unexpected error during extraction: {type(e).__name__} - {str(e)}", exc_info=True)
            logger.error(f"Traceback: {traceback.format_exc()}")
            extraction_errors.append(exception_to_error_detail(e, field="transcript"))
        
        # If extraction failed, return early with errors
        if extraction_errors or not result or not result.action_items:
            if not extraction_errors:
                extraction_errors.append(create_error_detail(
                    error_type="ValidationError",
                    error_code="NO_ACTION_ITEMS_FOUND",
                    message="No action items found in the transcript",
                    field="transcript",
                    details={"transcript_length": len(request.transcript)}
                ))
                logger.warning("No action items found in transcript")
            
            return ExtractAndCreateTasksResponse(
                success=False,
                action_items_extracted=0,
                tasks_created=0,
                tasks=[],
                meeting_date=None,
                participants=[],
                errors=extraction_errors,
                warnings=None
            )
        
        # Step 2: Create tasks in Airtable
        logger.info(f"Step 2: Creating {len(result.action_items)} tasks in Airtable")
        created_records = []
        error_details = []
        warnings = []
        
        try:
            airtable_service = AirtableService()
            created_records, task_errors = airtable_service.create_tasks_from_result(result)
            
            logger.info(f"Created {len(created_records)} tasks in Airtable")
            
            # Convert task errors to ErrorDetail objects
            for task_error in task_errors:
                error_details.append(create_error_detail(
                    error_type=task_error.get("error_type", "UnknownError"),
                    error_code=task_error.get("error_code", "TASK_CREATION_ERROR"),
                    message=task_error.get("message", "Unknown error"),
                    field="task",
                    details={
                        "item_index": task_error.get("item_index"),
                        "description": task_error.get("description")
                    }
                ))
            
            if error_details:
                logger.warning(f"Partial task creation: {len(error_details)} tasks failed, {len(created_records)} succeeded")
                warnings.append(f"{len(error_details)} out of {len(result.action_items)} tasks failed to create")
                
        except (AirtableConfigurationError, AirtableAuthenticationError, AirtableTableNotFoundError) as e:
            # These errors prevent any tasks from being created
            logger.error(f"Airtable configuration/auth error: {type(e).__name__} - {str(e)}", exc_info=True)
            error_details.append(exception_to_error_detail(e, field="airtable"))
        except (AirtableRateLimitError, AirtableFieldError, AirtableAPIError) as e:
            # These might allow partial success, but log the error
            logger.error(f"Airtable API error: {type(e).__name__} - {str(e)}", exc_info=True)
            error_details.append(exception_to_error_detail(e, field="airtable"))
        except TaskCreationError as e:
            # All tasks failed
            logger.error(f"Task creation error: {type(e).__name__} - {str(e)}", exc_info=True)
            error_details.append(exception_to_error_detail(e, field="task"))
        except Exception as e:
            logger.error(f"Unexpected error during task creation: {type(e).__name__} - {str(e)}", exc_info=True)
            logger.error(f"Traceback: {traceback.format_exc()}")
            error_details.append(exception_to_error_detail(e, field="task"))
        
        # Step 3: Format response
        tasks = []
        for i, record in enumerate(created_records):
            # Airtable records have 'id' and 'fields' keys
            record_id = record.get("id", "")
            fields = record.get("fields", {})
            item = result.action_items[i]
            
            # Get confidence score from item or fields
            confidence_score = str(getattr(item, 'confidence_score', 'medium'))
            if "Confidence Score" in fields:
                confidence_score = fields.get("Confidence Score", confidence_score)
            
            # Get urgency score from fields (calculated by Python)
            urgency_score = fields.get("Urgency Score", 0)
            if isinstance(urgency_score, str):
                try:
                    urgency_score = int(urgency_score)
                except ValueError:
                    urgency_score = 0
            
            tasks.append(AirtableTaskResponse(
                id=record_id,
                description=fields.get("Description", item.description),
                assignee=fields.get("Assignee") or item.assignee,
                deadline=fields.get("Deadline") or item.deadline,
                priority=fields.get("Priority", str(item.priority)),
                category=fields.get("Category") or item.category,
                status=fields.get("Status", "todo"),
                confidence_score=confidence_score,
                urgency_score=urgency_score,
                airtable_record_id=record_id
            ))
        
        # Determine success status
        success = len(created_records) == len(result.action_items) and len(error_details) == 0
        
        if success:
            logger.info(f"Successfully completed: extracted {len(result.action_items)} items, created {len(created_records)} tasks")
        else:
            logger.warning(f"Partial success: extracted {len(result.action_items)} items, created {len(created_records)} tasks, {len(error_details)} errors")
        
        response_obj = ExtractAndCreateTasksResponse(
            success=success,
            action_items_extracted=len(result.action_items),
            tasks_created=len(created_records),
            tasks=tasks,
            meeting_date=result.meeting_date,
            participants=result.participants,
            errors=error_details if error_details else None,
            warnings=warnings if warnings else None
        )
        
        return response_obj
        
    except Exception as e:
        logger.error(f"Unexpected error in extract_and_create_tasks: {type(e).__name__} - {str(e)}", exc_info=True)
        logger.error(f"Traceback: {traceback.format_exc()}")
        return ExtractAndCreateTasksResponse(
            success=False,
            action_items_extracted=0,
            tasks_created=0,
            tasks=[],
            meeting_date=None,
            participants=[],
            errors=[exception_to_error_detail(e)],
            warnings=None
        )


@router.get("/health", summary="Health check endpoint")
async def health_check():
    """Health check endpoint to verify the API is running."""
    return {"status": "healthy", "service": "action-items-extractor"}

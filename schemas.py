"""Request and response schemas for the API."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from baml_client.types import ActionItem, ActionItemsResult
from datetime import datetime
from utils.urgency_calculator import calculate_urgency_score


class TranscriptRequest(BaseModel):
    """Request model for transcript extraction."""
    transcript: str = Field(
        ...,
        description="The meeting transcript to extract action items from",
        example="[Meeting Date: 2024-11-15]\n[Participants: Alice, Bob]\n\nAlice: Hi Bob, thanks for the call.\nBob: Absolutely! I'm excited to get started."
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "transcript": """
      [Meeting Date: 2024-11-15]
      [Participants: Alice, Bob]

      Alice: Hi Bob, thanks for the call. I wanted to discuss the project status and next steps.

      Bob: Absolutely! I'm ready to move forward.

      Alice: Great. First, I need you to send me the updated project timeline by Friday.

      Bob: Got it. I'll have that ready by end of week.

      Alice: Perfect. Second, can you review the design mockups and provide feedback by Wednesday?

      Bob: Yes, I'll review those tonight and send you my comments by Wednesday morning.

      Alice: Awesome. Third, we need to schedule a training session for the team next week.

      Bob: I'll coordinate with the team and book a time today.

      Alice: Great. And lastly, I need the API credentials for the integration. Can you send those via our secure portal by Thursday?

      Bob: Yep, I'll do that tomorrow.

      Alice: Perfect. So to recap: timeline by Friday, design feedback by Wednesday, training scheduled for next week, and API credentials by Thursday.

      Bob: Yes, that all sounds good. Thanks, Alice!

      [END OF TRANSCRIPT]
                """
            }
        }


class ActionItemResponse(BaseModel):
    """Response model for a single action item."""
    description: str
    assignee: Optional[str] = None
    deadline: Optional[str] = None
    priority: str
    category: Optional[str] = None
    confidence_score: str  # "high", "medium", or "low"
    urgency_score: int  # Calculated urgency score (0-100) - Python-specific calculation


class ErrorDetail(BaseModel):
    """Detailed error information."""
    error_code: str
    error_type: str
    message: str
    field: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class ExtractActionItemsResponse(BaseModel):
    """Response model for extracted action items."""
    success: bool = True
    action_items: List[ActionItemResponse]
    meeting_date: Optional[str] = None
    participants: List[str]
    errors: Optional[List[ErrorDetail]] = None
    warnings: Optional[List[str]] = None

    @classmethod
    def from_baml_result(cls, result: ActionItemsResult) -> "ExtractActionItemsResponse":
        """Convert BAML ActionItemsResult to API response model."""
        action_items = []
        for item in result.action_items:
            confidence = str(getattr(item, 'confidence_score', 'medium'))
            
            # Calculate urgency score (Python-specific calculation)
            urgency_score = calculate_urgency_score(
                deadline=item.deadline,
                priority=str(item.priority),
                confidence_score=confidence,
                meeting_date=result.meeting_date
            )
            
            action_items.append(
                ActionItemResponse(
                    description=item.description,
                    assignee=item.assignee,
                    deadline=item.deadline,
                    priority=str(item.priority),  # Priority is a Literal union, convert to string
                    category=item.category,
                    confidence_score=confidence,
                    urgency_score=urgency_score,
                )
            )
        
        return cls(
            success=True,
            action_items=action_items,
            meeting_date=result.meeting_date,
            participants=result.participants,
            errors=None,
            warnings=None,
        )


class AirtableTaskResponse(BaseModel):
    """Response model for a single Airtable task."""
    id: str
    description: str
    assignee: Optional[str] = None
    deadline: Optional[str] = None
    priority: str
    category: Optional[str] = None
    status: str
    confidence_score: str
    urgency_score: int
    airtable_record_id: str


class ExtractAndCreateTasksResponse(BaseModel):
    """Response model for extract and create tasks operation."""
    success: bool = True
    action_items_extracted: int
    tasks_created: int
    tasks: List[AirtableTaskResponse]
    meeting_date: Optional[str] = None
    participants: List[str]
    errors: Optional[List[ErrorDetail]] = None
    warnings: Optional[List[str]] = None


class ErrorResponse(BaseModel):
    """Standard error response model."""
    success: bool = False
    error_code: str
    error_type: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


"""Utility for calculating urgency scores for action items."""

from datetime import datetime, timedelta
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def calculate_urgency_score(
    deadline: Optional[str],
    priority: str,
    confidence_score: str,
    meeting_date: Optional[str] = None
) -> int:
    """
    Calculate urgency score (0-100) based on multiple factors.
    
    This calculation requires Python's date manipulation capabilities and
    weighted scoring algorithms that are difficult to implement in automation
    platforms like Zapier or n8n.
    
    Scoring factors:
    - Base score from priority (high=60, medium=30, low=10)
    - Deadline proximity bonus (0-30 points based on days until deadline)
    - Confidence penalty (low confidence adds urgency to verify: +10 points)
    - Time since meeting (older items get urgency boost: +0-10 points)
    
    Args:
        deadline: ISO format date string (YYYY-MM-DD) or None
        priority: Task priority ("high", "medium", "low")
        confidence_score: AI confidence ("high", "medium", "low")
        meeting_date: Optional meeting date for time-based calculations (YYYY-MM-DD)
        
    Returns:
        Integer urgency score from 0-100 (higher = more urgent)
    """
    today = datetime.now().date()
    
    # Base score from priority
    priority_scores = {
        "high": 60,
        "medium": 30,
        "low": 10
    }
    base_score = priority_scores.get(priority.lower(), 30)
    
    # Deadline proximity bonus (0-30 points)
    deadline_bonus = 0
    if deadline:
        try:
            deadline_date = datetime.strptime(deadline, "%Y-%m-%d").date()
            days_until_deadline = (deadline_date - today).days
            
            if days_until_deadline < 0:
                # Past deadline - maximum urgency
                deadline_bonus = 30
            elif days_until_deadline == 0:
                # Due today - very urgent
                deadline_bonus = 28
            elif days_until_deadline <= 1:
                # Due tomorrow - urgent
                deadline_bonus = 25
            elif days_until_deadline <= 3:
                # Due within 3 days - high urgency
                deadline_bonus = 20
            elif days_until_deadline <= 7:
                # Due within a week - moderate urgency
                deadline_bonus = 15
            elif days_until_deadline <= 14:
                # Due within 2 weeks - low urgency
                deadline_bonus = 8
            elif days_until_deadline <= 30:
                # Due within a month - minimal urgency
                deadline_bonus = 3
            # More than 30 days = 0 bonus
        except ValueError:
            logger.warning(f"Invalid deadline format: {deadline}")
    else:
        # No deadline - slight urgency boost if it's been a while since meeting
        if meeting_date:
            try:
                meeting = datetime.strptime(meeting_date, "%Y-%m-%d").date()
                days_since_meeting = (today - meeting).days
                if days_since_meeting > 7:
                    # Over a week old with no deadline - add some urgency
                    deadline_bonus = 5
            except ValueError:
                pass
    
    # Confidence penalty/bonus
    # Low confidence items need verification (adds urgency)
    confidence_adjustment = {
        "low": 10,    # Low confidence = urgent to verify
        "medium": 0,  # Medium confidence = neutral
        "high": -5    # High confidence = slightly less urgent (more reliable)
    }
    confidence_bonus = confidence_adjustment.get(confidence_score.lower(), 0)
    
    # Time since meeting bonus (for items without deadlines)
    # Older items that haven't been completed are more urgent
    time_bonus = 0
    if meeting_date and not deadline:
        try:
            meeting = datetime.strptime(meeting_date, "%Y-%m-%d").date()
            days_since_meeting = (today - meeting).days
            
            if days_since_meeting > 14:
                # Over 2 weeks old - add urgency
                time_bonus = 10
            elif days_since_meeting > 7:
                # Over a week old - moderate urgency
                time_bonus = 5
        except ValueError:
            pass
    
    # Calculate total score (capped at 100)
    total_score = base_score + deadline_bonus + confidence_bonus + time_bonus
    return min(100, max(0, total_score))


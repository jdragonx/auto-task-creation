// Defining data models for action items extracted from meeting transcripts
class ActionItem {
  description string
  assignee string?
  deadline string?
  priority "high" | "medium" | "low"
  category string?
  confidence_score "high" | "medium" | "low"  // How certain the AI is about this extraction
}

class ActionItemsResult {
  action_items ActionItem[]
  meeting_date string?
  participants string[]
}

// Create a function to extract action items from a meeting transcript
function ExtractActionItems(transcript: string) -> ActionItemsResult {
  // Use a custom client from clients.baml or a provider/model-name
  // You can also use custom LLM params with a custom client name from clients.baml like "client CustomGPT5" or "client CustomSonnet4"
  client "openai-responses/gpt-5-mini" // Set OPENAI_API_KEY to use this client.
  prompt #"
    Extract action items from this meeting transcript:
    {{ transcript }}

    Instructions:
    1. Identify all action items (tasks, to-dos, commitments) mentioned in the conversation
    2. For each action item, extract all its fields according to the format.
    3. Extract the meeting date if mentioned in the transcript (format: YYYY-MM-DD)
    4. Extract all participants mentioned in the transcript
    5. For each action item, assign a confidence_score:
       - "high": Clear, explicit commitment with specific details (e.g., "I'll send you the list by Friday")
       - "medium": Somewhat clear but may need interpretation (e.g., "We should probably review those templates")
       - "low": Implied or uncertain action item that might not be a real commitment

    IMPORTANT DATE FORMATTING RULES:
    - All dates (deadline and meeting_date) MUST be in ISO 8601 format: YYYY-MM-DD (e.g., 2024-11-15)
    - Parse natural language dates relative to the meeting date:
      * "by Friday" / "by end of week" → Calculate the actual Friday date after the meeting
      * "by Wednesday" → Calculate the actual Wednesday date
      * "tomorrow" → Meeting date + 1 day
      * "next week" → Calculate the date 7 days after meeting date
      * "today" → Use the meeting date
      * "by [specific date]" → Convert to YYYY-MM-DD format
    - If the meeting date is not provided, use today's date as the reference point
    - If a deadline cannot be determined from context, set deadline to null
    - Examples:
      * Meeting date: 2024-11-15, "by Friday" → 2024-11-22 (the Friday after the meeting)
      * Meeting date: 2024-11-15, "by Wednesday" → 2024-11-20 (the Wednesday after the meeting)
      * Meeting date: 2024-11-15, "tomorrow" → 2024-11-16
      * Meeting date: 2024-11-15, "end of week" → 2024-11-22 (Friday of that week)

    Make sure that you distinguish between action items required to be done after the meeting, and action items that are going to be performed during the meeting.

    For example, an action item to extract could be:
    - "Send a list of all your lead sources by Friday."
    - "Review the email templates and provide feedback by Wednesday."

    An action item that is going to be performed during the meeting should NOT be included:
    - "I wanted to walk through where we are with your setup" (this is discussion, not an action item)
    - "Let's review the current status" (this is happening now, not a future task)

    If an action item is going to be performed during the meeting (it's an overview of what is being discussed, or is going to be discussed for example), then it should not be included in the action items.

    Focus on actionable items where someone is committed to doing something, not just general discussion points.

    {{ ctx.output_format }}
  "#
}



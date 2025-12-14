# Airtable Configuration Guide

This guide explains how to configure your Airtable base to receive action items from the API with all the smart features including confidence scoring.

## Required Fields

Your Airtable table must have the following fields. The field names must match exactly (case-sensitive):

### Required Core Fields

1. **Description** (Single line text)
   - Field Type: `Single line text`
   - Required: Yes
   - Description: The action item description

2. **Priority** (Single select)
   - Field Type: `Single select`
   - Options: `high`, `medium`, `low`
   - Required: Yes
   - Description: Task priority level

3. **Status** (Single select)
   - Field Type: `Single select`
   - Options: `todo`, `in progress`, `done`, `cancelled` (or your custom statuses)
   - Required: Yes
   - Default: `todo`
   - Description: Current status of the task

4. **Confidence Score** (Single select)
   - Field Type: `Single select`
   - Options: `high`, `medium`, `low`
   - Required: Yes
   - Description: AI confidence level in the extraction accuracy
   - Use Case: Filter tasks by confidence to review low-confidence extractions

5. **Urgency Score** (Number) - Python Calculated
   - Field Type: `Number`
   - Format: Integer (0-100)
   - Required: Yes
   - Description: Calculated urgency score combining deadline proximity, priority, confidence, and time factors
   - Use Case: Sort/filter tasks by urgency, create views for most urgent items
   - **Note**: This is a Python-calculated field that cannot be replicated in automation platforms like Zapier or n8n

### Optional Fields

5. **Assignee** (Single line text)
   - Field Type: `Single line text`
   - Required: No
   - Description: Person assigned to complete the task

6. **Deadline** (Date)
   - Field Type: `Date`
   - Time: No (date only)
   - Required: No
   - Description: Task deadline date

7. **Category** (Single line text)
   - Field Type: `Single line text`
   - Required: No
   - Description: Task category/type

8. **Meeting Date** (Date)
   - Field Type: `Date`
   - Time: No (date only)
   - Required: No
   - Description: Date of the meeting where the task was discussed

9. **Participants** (Single line text)
    - Field Type: `Single line text`
    - Required: No
    - Description: Meeting participants (comma-separated)

## Step-by-Step Setup

### 1. Create Your Airtable Base

1. Go to [Airtable.com](https://airtable.com) and sign in
2. Create a new base or use an existing one
3. Create a new table (or use existing) - name it "Action Items" (or any name you prefer)

### 2. Add Required Fields

For each field listed above:

1. Click the "+" button in the field header to add a new field
2. Enter the exact field name (case-sensitive)
3. Select the correct field type
4. Configure options as specified above

**Quick Field Creation Order:**
```
1. Description (Single line text) - Required
2. Priority (Single select: high, medium, low) - Required
3. Status (Single select: todo, in progress, done) - Required
4. Confidence Score (Single select: high, medium, low) - Required
5. Urgency Score (Number: 0-100) - Required - Python Calculated
6. Assignee (Single line text) - Optional
7. Deadline (Date) - Optional
8. Category (Single line text) - Optional
9. Meeting Date (Date) - Optional
10. Participants (Single line text) - Optional
```

### 3. Configure Field Options

#### For Single Select Fields (Priority, Status, Confidence Score):

1. Click on the field header
2. Select "Customize field type"
3. Choose "Single select"
4. Add options one by one:
   - For **Priority**: `high`, `medium`, `low`
   - For **Status**: `todo`, `in progress`, `done` (add more as needed)
   - For **Confidence Score**: `high`, `medium`, `low`

#### For Number Fields (Urgency Score):

1. Click on the field header
2. Select "Customize field type"
3. Choose "Number"
4. Set format to "Integer" (no decimals)
5. Optional: Set min value to 0 and max value to 100

#### For Date Fields (Deadline, Meeting Date):

1. Click on the field header
2. Select "Customize field type"
3. Choose "Date"
4. Uncheck "Include time" (we only use dates, not times)

## Urgency Score Calculation

The **Urgency Score** is a Python-calculated field (0-100) that combines multiple factors:

- **Base Score from Priority**: High=60, Medium=30, Low=10
- **Deadline Proximity Bonus**: 0-30 points based on days until deadline
  - Past deadline: +30
  - Due today: +28
  - Due tomorrow: +25
  - Due within 3 days: +20
  - Due within 7 days: +15
  - Due within 14 days: +8
  - Due within 30 days: +3
- **Confidence Adjustment**: Low confidence adds +10 (needs verification), High confidence -5
- **Time Since Meeting**: Items without deadlines get urgency boost if they're old

This calculation requires Python's date manipulation and weighted scoring algorithms, making it impossible to replicate in automation platforms like Zapier or n8n.

### Using Urgency Scores

You can use the Urgency Score to:

1. **Sort by Urgency**: Create views sorted by Urgency Score (descending) to see most urgent tasks first
2. **Filter High-Urgency Tasks**: Create a view showing tasks with Urgency Score > 70
3. **Automation Triggers**: Set up automations for tasks with Urgency Score > 80
4. **Dashboard Views**: Create a "Urgent Tasks" view for quick access

### 4. Get Your Airtable Credentials

1. Go to [Airtable Account](https://airtable.com/account)
2. Scroll to "API" section
3. Copy your **Personal Access Token** (starts with `pat...`)
4. Go to your base
5. Click "Help" → "API documentation"
6. Copy your **Base ID** (starts with `app...`)
7. Note your **Table Name** (the name you gave your table)

### 5. Set Environment Variables

Set these environment variables in your `.env` file or system:

```bash
AIRTABLE_API_KEY=pat...your_token_here
AIRTABLE_BASE_ID=app...your_base_id_here
AIRTABLE_TABLE_NAME=Action Items  # or whatever you named your table
```

## Using Confidence Scores

You can use the Confidence Score field to:

1. **Filter Low-Confidence Tasks**: Create a view showing only tasks with `low` confidence for manual review
2. **Automation Triggers**: Set up automations that flag low-confidence tasks for verification
3. **Quality Control**: Track extraction accuracy over time

## Troubleshooting

### Field Not Found Error

- **Problem**: API returns "Airtable field error"
- **Solution**: Check that field names match exactly (case-sensitive)
- **Check**: Field names in Airtable must match: `Description`, `Priority`, `Status`, `Confidence Score`, `Urgency Score`

### Date Format Issues

- **Problem**: Dates not appearing correctly
- **Solution**: Ensure date fields are set to "Date" type (not "Date with time")
- **Check**: Field settings → Uncheck "Include time"

### Single Select Options Mismatch

- **Problem**: Values not saving in single select fields
- **Solution**: Ensure all options are added to the field
- **Check**: Priority must have: `high`, `medium`, `low`
- **Check**: Confidence Score must have: `high`, `medium`, `low`

## Field Name Reference

Here's a quick reference of all field names (copy-paste friendly):

```
Description
Priority
Status
Confidence Score
Urgency Score
Assignee
Deadline
Category
Meeting Date
Participants
```

**Important**: Field names are case-sensitive! Make sure they match exactly.


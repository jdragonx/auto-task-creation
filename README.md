# Action Items Extractor

An AI-powered system that extracts action items from meeting transcripts and automatically creates tasks in Airtable. Built with FastAPI, BAML, and OpenAI.

## 🎯 Overview

This system intelligently extracts action items from meeting transcripts, including:
- Task descriptions
- Assignees
- Deadlines (with natural language parsing)
- Priorities (high/medium/low)
- Categories
- Confidence scores (AI certainty level)
- Urgency scores (calculated 0-100)

The extracted items are automatically created as tasks in your Airtable workspace, ready for tracking and management.

## ✨ Features

- **AI-Powered Extraction**: Uses OpenAI GPT models via BAML to intelligently extract action items from any meeting transcript
- **Natural Language Processing**: Parses deadlines from natural language ("by Friday", "tomorrow", "next week")
- **Smart Categorization**: Automatically categorizes tasks based on context
- **Assignee Detection**: Identifies who is responsible for each task
- **Priority Tagging**: Assigns priority levels based on context and urgency keywords
- **Confidence Scoring**: Provides AI confidence levels for quality control
- **Urgency Calculation**: Calculates urgency scores (0-100) combining deadline proximity, priority, and confidence
- **Error Handling**: Comprehensive error handling with detailed error messages
- **n8n Integration**: Ready-to-use n8n workflow for automation
- **RESTful API**: Clean API design optimized for automation platforms

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.13+** installed
- **uv** package manager (recommended) or pip
- **Docker** and **Docker Compose** (optional, for n8n)
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **Airtable Account** with:
  - Personal Access Token
  - Base ID
  - Table configured (see [Airtable Setup Guide](documentation/AIRTABLE_SETUP.md))

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd auto-task-creation
```

### Step 2: Install Dependencies

This project uses `uv` for dependency management (recommended) or you can use `pip`.

#### Option A: Using uv (Recommended)

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv sync
```

#### Option B: Using pip

```bash
# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
```

### Step 3: Generate BAML Client Code

The BAML schema needs to be compiled to generate Python client code:

```bash
# If using uv
uv run baml-cli generate

# If using pip
baml-cli generate
```

This creates the `baml_client/` directory with generated Python code.

### Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env  # If you have an example file
# Or create .env manually
```

Add the following environment variables:

```env
# OpenAI API Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# Airtable Configuration
AIRTABLE_API_KEY=pat-your-airtable-token-here
AIRTABLE_BASE_ID=app-your-base-id-here
AIRTABLE_TABLE_NAME=Action Items

# Optional: Logging
BAML_LOG=INFO
```

**Where to get these values:**

- **OPENAI_API_KEY**: [OpenAI Platform](https://platform.openai.com/api-keys)
- **AIRTABLE_API_KEY**: [Airtable Account Settings](https://airtable.com/account) → Personal access tokens
- **AIRTABLE_BASE_ID**: Open your Airtable base → Help → API documentation
- **AIRTABLE_TABLE_NAME**: The name of your table in Airtable (default: "Action Items")

### Step 5: Configure Airtable

Before running the application, you need to set up your Airtable base with the required fields.

**📖 See the detailed guide:** [Airtable Setup Guide](documentation/AIRTABLE_SETUP.md)

Quick summary:
1. Create a table named "Action Items" (or your preferred name)
2. Add required fields:
   - `Description` (Single line text)
   - `Priority` (Single select: high, medium, low)
   - `Status` (Single select: todo, in progress, done)
   - `Confidence Score` (Single select: high, medium, low)
   - `Urgency Score` (Number: 0-100)
3. Add optional fields as needed (Assignee, Deadline, Category, etc.)

## 🏃 Running the Application

### Start the API Server

```bash
# Using uv
uv run python main.py

# If using pip
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Verify Installation

Test the health endpoint:

```bash
curl http://localhost:8000/health
```

You should see:
```json
{"status": "healthy", "service": "action-items-extractor"}
```

## 📡 API Usage

### Endpoints

#### 1. Extract Action Items Only

**POST** `/api/v1/extract-action-items`

Extracts action items from a transcript without creating tasks in Airtable.

**Request:**
```json
{
  "transcript": "[Meeting Date: 2024-11-15]\n[Participants: Alice, Bob]\n\nAlice: I'll send you the list by Friday.\nBob: Perfect!"
}
```

**Response:**
```json
{
  "success": true,
  "action_items": [
    {
      "description": "Send project timeline",
      "assignee": "Alice",
      "deadline": "2024-11-22",
      "priority": "high",
      "category": "Project Management",
      "confidence_score": "high",
      "urgency_score": 85
    }
  ],
  "meeting_date": "2024-11-15",
  "participants": ["Alice", "Bob"],
  "errors": null,
  "warnings": null
}
```

#### 2. Extract and Create Tasks

**POST** `/api/v1/extract-and-create-tasks`

Extracts action items and automatically creates tasks in Airtable.

**Request:** Same as above

**Response:**
```json
{
  "success": true,
  "action_items_extracted": 4,
  "tasks_created": 4,
  "tasks": [
    {
      "id": "rec123...",
      "description": "Send project timeline",
      "assignee": "Alice",
      "deadline": "2024-11-22",
      "priority": "high",
      "category": "Project Management",
      "status": "todo",
      "confidence_score": "high",
      "urgency_score": 85,
      "airtable_record_id": "rec123..."
    }
  ],
  "meeting_date": "2024-11-15",
  "participants": ["Alice", "Bob"],
  "errors": null,
  "warnings": null
}
```

### Testing with cURL

```bash
curl -X POST "http://localhost:8000/api/v1/extract-action-items" \
  -H "Content-Type: application/json" \
  -d '{
    "transcript": "[Meeting Date: 2024-11-15]\n[Participants: Alice, Bob]\n\nAlice: I will send you the list by Friday.\nBob: Perfect!"
  }'
```

## 🔄 n8n Workflow Setup

This project includes a ready-to-use n8n workflow for automation.

### Step 1: Start n8n (Optional)

If you want to use the included Docker Compose setup:

```bash
docker-compose up -d
```

n8n will be available at: http://localhost:5678
- Username: `admin`
- Password: `admin` (change in production!)

### Step 2: Import the Workflow

1. Open n8n at http://localhost:5678
2. Click **"Workflows"** in the sidebar
3. Click **"Import from File"** or use the **"+"** button → **"Import from File"**
4. Select the file: `documentation/n8n_workflow.json`
5. The workflow will be imported

### Step 3: Configure the Workflow

The imported workflow includes:

1. **Manual Trigger** - For testing
2. **Edit Fields** - Set your transcript here (or connect to a transcript source)
3. **HTTP Request** - Calls the API endpoint
4. **If** - Checks if the request was successful
5. **HTTP Request1/2** - Sends notifications (optional)

**Update the API URL:**

1. Click on the **"HTTP Request"** node
2. Update the URL to match your server:
   - Local: `http://localhost:8000/api/v1/extract-and-create-tasks`
   - Remote: `http://your-server-ip:8000/api/v1/extract-and-create-tasks`
3. Save the workflow

**Configure Notifications (Optional):**

The workflow uses [ntfy.sh](https://ntfy.sh) for simple notifications:

1. Install the ntfy app on your phone
2. Subscribe to a topic (e.g., `your-topic-name`)
3. Update the ntfy URLs in the workflow nodes
4. Or remove the notification nodes if not needed

### Step 4: Test the Workflow

1. Click **"Execute Workflow"** button
2. Check the execution results
3. Verify tasks were created in Airtable

## 🧪 Testing

### Test with Sample Transcript

```bash
curl -X POST "http://localhost:8000/api/v1/extract-and-create-tasks" \
  -H "Content-Type: application/json" \
  -d @- << 'EOF'
{
  "transcript": "[Meeting Date: 2024-11-15]\n[Participants: Alice, Bob]\n\nAlice: Hi Bob, thanks for the call. I wanted to discuss the project status.\n\nBob: Absolutely! I'm ready to move forward.\n\nAlice: Great. First, I need you to send me the updated project timeline by Friday.\n\nBob: Got it. I'll have that ready by end of week.\n\nAlice: Perfect. Second, can you review the design mockups and provide feedback by Wednesday?\n\nBob: Yes, I'll review those tonight and send you my comments by Wednesday morning.\n\n[END OF TRANSCRIPT]"
}
EOF
```

## 📚 Documentation

- **[Airtable Setup Guide](documentation/AIRTABLE_SETUP.md)** - Detailed instructions for configuring Airtable
- **[n8n Workflow](documentation/n8n_workflow.json)** - Ready-to-import n8n workflow

## 🏗️ Project Structure

```
auto-task-creation/
├── api/
│   └── routes.py              # API endpoints
├── baml_src/
│   ├── action_items.baml       # BAML schema and prompts
│   └── clients.baml           # LLM client configuration
├── baml_client/               # Generated BAML client code
├── services/
│   ├── action_item_extractor.py  # Extraction service
│   └── airtable_service.py       # Airtable integration
├── utils/
│   ├── error_handler.py          # Error handling utilities
│   └── urgency_calculator.py     # Urgency score calculation
├── documentation/
│   ├── AIRTABLE_SETUP.md         # Airtable configuration guide
│   └── n8n_workflow.json          # n8n workflow file
├── main.py                    # FastAPI application entry point
├── schemas.py                 # Pydantic models
├── config.py                  # Configuration management
├── exceptions.py              # Custom exceptions
├── docker-compose.yml         # n8n Docker setup
├── pyproject.toml             # Project dependencies
└── README.md                  # This file
```

## 🔧 How It Works

1. **Transcript Input**: The system accepts meeting transcripts in various formats
2. **AI Extraction**: Uses OpenAI GPT models via BAML to extract:
   - Action items with descriptions
   - Assignees (who is responsible)
   - Deadlines (parsed from natural language)
   - Priorities (high/medium/low)
   - Categories
   - Confidence scores
3. **Urgency Calculation**: Calculates urgency scores (0-100) based on:
   - Priority level
   - Deadline proximity
   - Confidence score
   - Time since meeting
4. **Airtable Integration**: Creates tasks in Airtable with all extracted information
5. **Error Handling**: Provides detailed error messages for troubleshooting

## 🐛 Troubleshooting

### API Not Starting

**Problem:** `ModuleNotFoundError` or import errors

**Solution:**
```bash
# Regenerate BAML client code
baml-cli generate

# Reinstall dependencies
uv sync  # or pip install -e .
```

### Airtable Errors

**Problem:** "Airtable field error" or "Table not found"

**Solutions:**
1. Check field names match exactly (case-sensitive)
2. Verify all required fields exist in your table
3. Check your API key and base ID
4. See [Airtable Setup Guide](documentation/AIRTABLE_SETUP.md) for details

### OpenAI API Errors

**Problem:** "LLM API key error" or rate limit errors

**Solutions:**
1. Verify `OPENAI_API_KEY` is set correctly in `.env`
2. Check your OpenAI account has credits
3. Wait if you hit rate limits

### n8n Can't Connect to API

**Problem:** Connection refused or timeout

**Solutions:**
1. Ensure the API is running: `python main.py`
2. Check the API URL in n8n workflow matches your server
3. If using Docker, use `host.docker.internal` instead of `localhost`
4. Verify firewall settings allow connections

### BAML Generation Errors

**Problem:** `baml-cli: command not found`

**Solution:**
```bash
# Install baml-cli
pip install baml-cli

# Or use uv
uv tool install baml-cli
```

## 🔒 Security Notes

- **Never commit `.env` files** to version control
- Change n8n default credentials in production
- Restrict CORS origins in production (currently allows all)
- Use environment-specific API keys
- Rotate API keys regularly

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues or questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the [Airtable Setup Guide](documentation/AIRTABLE_SETUP.md)
3. Check API documentation at http://localhost:8000/docs
4. Open an issue on GitHub

---

**Built with:** FastAPI, BAML, OpenAI, Airtable, n8n

"""Configuration settings for the application."""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class AirtableConfig:
    """Configuration for Airtable integration."""
    
    @staticmethod
    def get_api_key() -> str:
        """Get Airtable API key from environment variable."""
        api_key = os.getenv("AIRTABLE_API_KEY")
        if not api_key:
            raise ValueError(
                "AIRTABLE_API_KEY environment variable is not set. "
                "Please set it using: export AIRTABLE_API_KEY=your_token"
            )
        return api_key
    
    @staticmethod
    def get_base_id() -> str:
        """Get Airtable Base ID from environment variable."""
        base_id = os.getenv("AIRTABLE_BASE_ID")
        if not base_id:
            raise ValueError(
                "AIRTABLE_BASE_ID environment variable is not set. "
                "Please set it using: export AIRTABLE_BASE_ID=your_base_id"
            )
        return base_id
    
    @staticmethod
    def get_table_name() -> str:
        """Get Airtable table name from environment variable."""
        table_name = os.getenv("AIRTABLE_TABLE_NAME", "Action Items")
        return table_name


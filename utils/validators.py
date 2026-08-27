"""
Input and output validators
"""

from typing import Dict, Any, Optional
from models import ActionItem

def validate_meeting_notes(notes: str) -> bool:
    """Validate meeting notes input"""
    if not notes or not isinstance(notes, str):
        return False
    if len(notes.strip()) == 0:
        return False
    if len(notes) > 10000:  # Max 10k characters
        return False
    return True

def validate_action_items(items: list) -> bool:
    """Validate action items output"""
    if not items:
        return False
    if not isinstance(items, list):
        return False
    for item in items:
        if not hasattr(item, 'task') or not item.task:
            return False
        if not hasattr(item, 'owner'):
            return False
    return True

def sanitize_input(text: str) -> str:
    """Sanitize input text"""
    if not text:
        return ""
    # Remove excessive whitespace
    text = ' '.join(text.split())
    # Remove control characters
    import re
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    return text

def get_error_response(error_type: str, message: str) -> Dict[str, Any]:
    """Generate standardized error response"""
    return {
        "success": False,
        "error": error_type,
        "message": message,
        "status": "failed"
    }
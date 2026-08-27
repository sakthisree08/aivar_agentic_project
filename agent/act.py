"""
Act Step - Execute tools based on decision
"""

from typing import Dict, Any, List
from tools.extract import extract_action_items
from tools.validate import validate_action_items
from models import ActionItem

def act(decision: Dict[str, Any], memory_context: Dict = None) -> Dict[str, Any]:
    """
    Act step: Execute the tool decided by reason
    
    Args:
        decision: Decision from reason step
        memory_context: Optional memory for context
    
    Returns:
        Result of tool execution
    """
    
    action = decision.get("action")
    parameters = decision.get("parameters", {})
    
    result = {
        "action": action,
        "status": "pending",
        "data": None,
        "error": None
    }
    
    try:
        if action == "extract_action_items":
            notes = parameters.get("notes", "")
            items = extract_action_items(notes, memory_context)
            result["data"] = items
            result["status"] = "success"
            
        elif action == "validate_action_items":
            items = parameters.get("items", [])
            if not items:
                # Try to get from previous result
                items = parameters.get("previous_result", [])
            
            if isinstance(items, list) and len(items) > 0:
                if isinstance(items[0], ActionItem):
                    validation = validate_action_items(items, parameters.get("notes", ""))
                    result["data"] = validation
                    result["status"] = "success"
                else:
                    # Items are dicts, convert to ActionItems
                    from models import ActionItem
                    action_items = [ActionItem(**item) if isinstance(item, dict) else item for item in items]
                    validation = validate_action_items(action_items, parameters.get("notes", ""))
                    result["data"] = validation
                    result["status"] = "success"
            else:
                result["error"] = "No items to validate"
                result["status"] = "failed"
        
        elif action == "complete":
            result["data"] = {"message": "Task complete"}
            result["status"] = "success"
        
        else:
            result["error"] = f"Unknown action: {action}"
            result["status"] = "failed"
            
    except Exception as e:
        result["error"] = str(e)
        result["status"] = "failed"
    
    return result
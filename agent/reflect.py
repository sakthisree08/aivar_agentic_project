"""
Reflect Step - Evaluate outcome and decide if complete
"""

from typing import Dict, Any, List
from models import ActionItem

def reflect(result: Dict[str, Any], iteration: int, max_iterations: int) -> Dict[str, Any]:
    """
    Reflect step: Evaluate if task is complete or needs more work
    
    Args:
        result: Result from act step
        iteration: Current iteration number
        max_iterations: Maximum allowed iterations
    
    Returns:
        Reflection dict with completion status
    """
    
    reflection = {
        "iteration": iteration,
        "is_complete": False,
        "reason": "",
        "needs_retry": False,
        "retry_reason": "",
        "next_action": None
    }
    
    # Check if max iterations reached
    if iteration >= max_iterations - 1:
        reflection["is_complete"] = True
        reflection["reason"] = "Max iterations reached"
        return reflection
    
    # Check action status
    status = result.get("status")
    if status == "failed":
        reflection["needs_retry"] = True
        reflection["retry_reason"] = result.get("error", "Unknown error")
        reflection["next_action"] = "retry_extract"
        return reflection
    
    data = result.get("data")
    
    # Check if we extracted action items
    if result.get("action") == "extract_action_items":
        if isinstance(data, list):
            if len(data) == 0:
                reflection["is_complete"] = True
                reflection["reason"] = "No action items found"
            else:
                # Check if items need validation
                needs_validation = False
                for item in data:
                    if item.needs_clarification or item.owner == "Unknown":
                        needs_validation = True
                        break
                
                if needs_validation:
                    reflection["is_complete"] = False
                    reflection["reason"] = "Some items need clarification or validation"
                    reflection["next_action"] = "validate_action_items"
                else:
                    reflection["is_complete"] = True
                    reflection["reason"] = "All items extracted successfully"
    
    elif result.get("action") == "validate_action_items":
        if isinstance(data, dict):
            if data.get("valid", True):
                reflection["is_complete"] = True
                reflection["reason"] = "Validation passed"
                reflection["stats"] = data.get("stats", {})
            else:
                reflection["is_complete"] = False
                reflection["reason"] = "Validation failed"
                reflection["issues"] = data.get("issues", [])
                reflection["next_action"] = "extract_action_items"
    
    else:
        # Complete action
        reflection["is_complete"] = True
        reflection["reason"] = "Task completed"
    
    return reflection
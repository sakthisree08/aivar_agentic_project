"""
Tool 2: Validate Action Items
Check for hallucinations, duplicates, and completeness
"""

from typing import List, Dict, Any
from models import ActionItem

def validate_action_items(items: List[ActionItem], original_notes: str) -> Dict[str, Any]:
    """
    Validate extracted action items
    
    Args:
        items: List of ActionItem objects
        original_notes: Original meeting notes
    
    Returns:
        Validation report with issues and suggestions
    """
    
    validation = {
        "valid": True,
        "issues": [],
        "suggestions": [],
        "stats": {
            "total": len(items),
            "unknown_owners": 0,
            "missing_deadlines": 0,
            "needs_clarification": 0,
            "hallucination_risk": 0
        }
    }
    
    # Check each item
    for item in items:
        # Check for unknown owners
        if item.owner == "Unknown" or not item.owner.strip():
            validation["stats"]["unknown_owners"] += 1
            validation["issues"].append(f"Item '{item.task}' has no owner")
            validation["suggestions"].append("Review meeting notes for owner")
        
        # Check for missing deadlines
        if item.deadline == "Not specified" or not item.deadline.strip():
            validation["stats"]["missing_deadlines"] += 1
        
        # Check clarification needed
        if item.needs_clarification:
            validation["stats"]["needs_clarification"] += 1
        
        # Check for potential hallucination (confidence too high with missing info)
        if item.confidence > 0.8 and item.owner == "Unknown":
            validation["stats"]["hallucination_risk"] += 1
            validation["issues"].append(f"Item '{item.task}' has high confidence but unknown owner - possible hallucination")
    
    # Check for duplicates (simple text matching)
    tasks = [item.task.lower().strip() for item in items]
    duplicates = len(tasks) - len(set(tasks))
    if duplicates > 0:
        validation["issues"].append(f"Found {duplicates} potential duplicate items")
        validation["suggestions"].append("Deduplicate action items")
    
    # Determine validity
    if validation["stats"]["hallucination_risk"] > 0:
        validation["valid"] = False
    
    # Summary
    validation["summary"] = f"""
Validation Summary:
- Total items: {validation['stats']['total']}
- Unknown owners: {validation['stats']['unknown_owners']}
- Missing deadlines: {validation['stats']['missing_deadlines']}
- Needs clarification: {validation['stats']['needs_clarification']}
- Hallucination risk: {validation['stats']['hallucination_risk']}
"""
    
    return validation
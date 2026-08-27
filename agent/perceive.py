"""
Perceive Step - Structure raw input
Takes meeting notes and memory context, prepares for reasoning
"""

from typing import Dict, Any
from models import Meeting

def perceive(meeting_notes: str, memory_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Perceive step: Structure and enrich raw input
    
    Args:
        meeting_notes: Raw meeting notes text
        memory_context: Retrieved memory (preferences, history)
    
    Returns:
        Dict with structured observation
    """
    observation = {
        "raw_text": meeting_notes,
        "length": len(meeting_notes),
        "word_count": len(meeting_notes.split()),
        "has_action_keywords": False,
        "mentioned_names": [],
        "memory_context": memory_context or {},
        "structured": {
            "sentences": meeting_notes.split('.'),
            "lines": meeting_notes.split('\n')
        }
    }
    
    # Simple keyword detection
    action_keywords = ["will", "need", "must", "should", "responsible", "owner", "deadline", "by"]
    for word in action_keywords:
        if word.lower() in meeting_notes.lower():
            observation["has_action_keywords"] = True
            break
    
    # Extract potential names (simple heuristic)
    # Look for capitalized words that might be names
    import re
    words = re.findall(r'\b[A-Z][a-z]+\b', meeting_notes)
    observation["mentioned_names"] = list(set(words))
    
    # Add memory influence
    if memory_context:
        preference = memory_context.get("preference")
        if preference:
            observation["formatting_preference"] = preference
    
    return observation
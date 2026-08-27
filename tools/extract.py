"""
Tool 1: Extract Action Items from Meeting Notes
"""

import json
from typing import List, Dict, Any
from config import Config
from models import ActionItem, Priority, Status

def extract_action_items(notes: str, memory_context: Dict = None) -> List[ActionItem]:
    """
    Extract action items from meeting notes using LLM
    
    Args:
        notes: Meeting notes text
        memory_context: Optional memory to influence extraction
    
    Returns:
        List of ActionItem objects
    """
    
    # Build prompt with memory context
    memory_prompt = ""
    if memory_context:
        preference = memory_context.get("preference")
        if preference:
            memory_prompt = f"\nUser preference: {preference}"
    
    prompt = f"""
Extract action items from these meeting notes:

{notes}

{memory_prompt}

Rules:
1. Extract ALL action items mentioned
2. If owner is not specified, use "Unknown"
3. If deadline is not specified, use "Not specified"
4. If ambiguous, set needs_clarification = True
5. DO NOT HALLUCINATE information
6. Priority: Check for words like "urgent", "asap", "immediately" → high, else medium

Return as JSON array:
[
    {{
        "task": "Action description",
        "owner": "Person or Unknown",
        "deadline": "Date or Not specified",
        "priority": "high/medium/low/unknown",
        "needs_clarification": true/false,
        "confidence": 0.0-1.0,
        "source_text": "Exact text this was from"
    }}
]
"""

    for attempt in range(Config.MAX_RETRIES):
        try:
            # Choose provider based on config
            if Config.LLM_PROVIDER == "groq":
                from groq import Groq
                client = Groq(api_key=Config.GROQ_API_KEY)
                model = Config.GROQ_MODEL
            else:
                import openai
                client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
                model = Config.OPENAI_MODEL
            
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You extract action items accurately. Never hallucinate information."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=1000
            )
            
            # Parse response
            response_text = response.choices[0].message.content.strip()
            
            # Clean JSON
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            items_data = json.loads(response_text)
            
            # Convert to ActionItem objects
            action_items = []
            for item in items_data:
                action_items.append(ActionItem(
                    task=item.get("task", "Unknown task"),
                    owner=item.get("owner", "Unknown"),
                    deadline=item.get("deadline", "Not specified"),
                    priority=Priority(item.get("priority", "unknown").lower()),
                    status=Status.PENDING,
                    source_text=item.get("source_text", ""),
                    needs_clarification=item.get("needs_clarification", False),
                    confidence=item.get("confidence", 0.7)
                ))
            
            return action_items
            
        except json.JSONDecodeError:
            if attempt == Config.MAX_RETRIES - 1:
                # Fallback: extract manually using regex
                return fallback_extract(notes)
        except Exception as e:
            print(f"⚠️ Extract error: {e}")
            if attempt == Config.MAX_RETRIES - 1:
                return fallback_extract(notes)
    
    return fallback_extract(notes)

def fallback_extract(notes: str) -> List[ActionItem]:
    """
    Fallback extraction using simple pattern matching
    """
    import re
    
    items = []
    
    # Look for sentences with action words
    action_patterns = [
        r'([A-Z][a-z]+)\s+will\s+([^.]+)',
        r'([A-Z][a-z]+)\s+needs?\s+to\s+([^.]+)',
        r'([A-Z][a-z]+)\s+should\s+([^.]+)',
        r'Something?\s+should\s+([^.]+)',
    ]
    
    for pattern in action_patterns:
        matches = re.findall(pattern, notes)
        for match in matches:
            if len(match) == 2:
                owner, task = match
            else:
                owner = "Unknown"
                task = match[0] if isinstance(match, tuple) else match
            
            items.append(ActionItem(
                task=task.strip(),
                owner=owner if owner != "Something" else "Unknown",
                deadline="Not specified",
                priority=Priority.UNKNOWN,
                status=Status.PENDING,
                source_text=notes,
                needs_clarification=True if owner == "Unknown" else False,
                confidence=0.5
            ))
    
    # If no items found, create a default one
    if not items:
        items.append(ActionItem(
            task="No clear action items found",
            owner="Unknown",
            deadline="Not specified",
            priority=Priority.UNKNOWN,
            status=Status.PENDING,
            source_text=notes,
            needs_clarification=True,
            confidence=0.3
        ))
    
    return items
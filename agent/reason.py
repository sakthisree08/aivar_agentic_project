"""
Reason Step - LLM decides what action to take
"""

import json
from typing import Dict, Any
from config import Config
from models import ActionItem
from utils.retry import retry_with_backoff

def reason(observation: Dict[str, Any], iteration: int) -> Dict[str, Any]:
    """
    Reason step: Consult LLM to decide next action
    
    Args:
        observation: Structured input from perceive
        iteration: Current loop iteration
    
    Returns:
        Decision dict with action and reasoning
    """
    
    # Prepare prompt for LLM
    prompt = f"""
You are an AI agent that extracts action items from meeting notes.

Current iteration: {iteration + 1}
Meeting notes: {observation['raw_text']}

Your job: Decide what action to take.

Available tools:
1. extract_action_items - Extract all action items from the notes
2. validate_action_items - Validate and clean extracted items

Rules:
- If this is the first iteration, ALWAYS call extract_action_items
- If there were issues in previous iterations, call validate_action_items
- If notes are unclear, call extract_action_items again with clarification

Memory context: {observation.get('memory_context', {})}

Respond in JSON format:
{{
    "action": "extract_action_items" OR "validate_action_items" OR "complete",
    "reasoning": "Brief explanation of why this action is needed",
    "parameters": {{
        "notes": "The meeting notes text"
    }}
}}
"""

    # Call LLM with retry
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
                    {"role": "system", "content": "You are a helpful assistant that extracts action items."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            # Parse JSON response
            decision_text = response.choices[0].message.content.strip()
            
            # Clean up markdown if present
            if "```json" in decision_text:
                decision_text = decision_text.split("```json")[1].split("```")[0]
            elif "```" in decision_text:
                decision_text = decision_text.split("```")[1].split("```")[0]
            
            decision = json.loads(decision_text)
            decision["iteration"] = iteration
            decision["attempt"] = attempt + 1
            
            return decision
            
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON Parse Error (attempt {attempt+1}): {e}")
            if attempt == Config.MAX_RETRIES - 1:
                # Fallback: default to extraction
                return {
                    "action": "extract_action_items",
                    "reasoning": "Fallback after parsing failure",
                    "parameters": {"notes": observation['raw_text']},
                    "iteration": iteration,
                    "attempt": attempt + 1
                }
                
        except Exception as e:
            print(f"⚠️ LLM Error (attempt {attempt+1}): {e}")
            if attempt == Config.MAX_RETRIES - 1:
                return {
                    "action": "extract_action_items",
                    "reasoning": f"Fallback after LLM error: {str(e)}",
                    "parameters": {"notes": observation['raw_text']},
                    "iteration": iteration,
                    "attempt": attempt + 1
                }
    
    # Final fallback
    return {
        "action": "extract_action_items",
        "reasoning": "Default fallback action",
        "parameters": {"notes": observation['raw_text']},
        "iteration": iteration
    }
"""
Agentic Loop - Orchestrates Perceive → Reason → Act → Reflect
This is the core of the system
"""

import time
import logging
from typing import Dict, Any, List, Optional
from config import Config
from memory.memory_store import get_memory_store
from agent.perceive import perceive
from agent.reason import reason
from agent.act import act
from agent.reflect import reflect
from models import ActionItem, Meeting, AuditLog

# Setup logging
logger = logging.getLogger(__name__)

def run_agent_loop(meeting_notes: str, session_id: str = "default", max_iterations: int = None) -> Dict[str, Any]:
    """
    Run the main agentic loop
    
    Args:
        meeting_notes: Raw meeting notes
        session_id: Session identifier for memory
        max_iterations: Override max iterations
    
    Returns:
        Final result with action items and metadata
    """
    
    if max_iterations is None:
        max_iterations = Config.MAX_ITERATIONS
    
    # Get memory instance
    memory = get_memory_store()
    
    # 1. Recall memory for this session
    memory_context = memory.recall(session_id)
    logger.info(f"Recalled memory for session {session_id}: {memory_context}")
    
    # Store results
    all_items = []
    iteration_logs = []
    current_result = None
    
    print(f"\n{'='*60}")
    print(f"🚀 Starting Agent Loop - Session: {session_id}")
    print(f"{'='*60}\n")
    
    for iteration in range(max_iterations):
        print(f"\n{'─'*60}")
        print(f"🔄 ITERATION {iteration + 1}/{max_iterations}")
        print(f"{'─'*60}")
        
        # Step 1: PERCEIVE
        print("\n📥 PERCEIVE: Structuring input...")
        start_time = time.time()
        observation = perceive(meeting_notes, memory_context)
        print(f"   ✅ Words: {observation['word_count']}, Has actions: {observation['has_action_keywords']}")
        if observation.get('formatting_preference'):
            print(f"   📝 Memory influence: {observation['formatting_preference']}")
        
        # Step 2: REASON
        print("\n🧠 REASON: Consulting LLM...")
        decision = reason(observation, iteration)
        print(f"   ✅ Action: {decision.get('action')}")
        print(f"   💭 Reason: {decision.get('reasoning')}")
        
        # Step 3: ACT
        print(f"\n⚡ ACT: Executing {decision.get('action')}...")
        start_time_act = time.time()
        result = act(decision, memory_context)
        act_duration = time.time() - start_time_act
        print(f"   ✅ Status: {result.get('status')}")
        
        if result.get('status') == 'success' and result.get('data'):
            if isinstance(result['data'], list):
                print(f"   📋 Found {len(result['data'])} action items")
                all_items = result['data']
            elif isinstance(result['data'], dict) and 'summary' in result['data']:
                print(f"   📋 {result['data']['summary']}")
        
        # Step 4: REFLECT
        print("\n🤔 REFLECT: Evaluating outcome...")
        reflection = reflect(result, iteration, max_iterations)
        print(f"   ✅ Complete: {reflection.get('is_complete')}")
        print(f"   💭 Reason: {reflection.get('reason')}")
        
        # Log the iteration
        iteration_log = {
            "iteration": iteration,
            "observation": observation,
            "decision": decision,
            "result": result,
            "reflection": reflection,
            "duration": time.time() - start_time
        }
        iteration_logs.append(iteration_log)
        
        # Store current result
        current_result = result
        
        # Check if complete
        if reflection.get('is_complete'):
            print(f"\n✅ Loop complete after {iteration + 1} iterations")
            break
        
        # Check if we need to retry
        if reflection.get('needs_retry'):
            print(f"⚠️ Retry needed: {reflection.get('retry_reason')}")
            # Continue loop
        
        # Update memory context for next iteration
        if iteration < max_iterations - 1:
            print(f"\n🔄 Preparing next iteration...")
    
    # Final processing
    print(f"\n{'='*60}")
    print(f"📋 FINAL RESULT")
    print(f"{'='*60}")
    
    # Save to memory
    if all_items:
        memory.save(session_id, "last_actions", str(len(all_items)))
        memory.save(session_id, "last_meeting_date", time.strftime("%Y-%m-%d %H:%M:%S"))
        print(f"💾 Saved to memory: {len(all_items)} actions")
    
    # Format output
    final_output = format_output(all_items, memory_context)
    
    # Save to database (will implement later)
    
    return {
        "success": True,
        "action_items": all_items,
        "iterations": iteration + 1,
        "iteration_logs": iteration_logs,
        "memory_context": memory_context,
        "formatted_output": final_output
    }

def format_output(action_items: List[ActionItem], memory_context: Dict = None) -> str:
    """
    Format action items for display
    Respects memory preferences
    """
    
    if not action_items:
        return "No action items found."
    
    # Check memory for formatting preference
    preference = memory_context.get("preference", "") if memory_context else ""
    
    output_lines = []
    
    # Check if grouping by owner is preferred
    if "group" in preference.lower() or "owner" in preference.lower():
        # Group by owner
        grouped = {}
        for item in action_items:
            owner = item.owner
            if owner not in grouped:
                grouped[owner] = []
            grouped[owner].append(item)
        
        for owner, items in grouped.items():
            output_lines.append(f"\n📌 {owner.upper()}:")
            for i, item in enumerate(items, 1):
                output_lines.append(f"   {i}. {item.task}")
                if item.deadline != "Not specified":
                    output_lines.append(f"      📅 Deadline: {item.deadline}")
                if item.needs_clarification:
                    output_lines.append(f"      ❓ Needs clarification")
    else:
        # Flat list
        for i, item in enumerate(action_items, 1):
            output_lines.append(f"\n{i}. 🎯 {item.task}")
            output_lines.append(f"   👤 Owner: {item.owner}")
            output_lines.append(f"   📅 Deadline: {item.deadline}")
            if item.needs_clarification:
                output_lines.append(f"   ❓ Needs clarification")
    
    return "\n".join(output_lines)
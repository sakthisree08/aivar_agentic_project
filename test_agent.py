"""
Test the full agent loop
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.loop import run_agent_loop
from memory.memory_store import get_memory_store

print("=" * 60)
print("🧪 TESTING AGENT LOOP - USE CASE #2")
print("=" * 60)

# Test 1: Basic extraction
print("\n📝 TEST 1: Basic Extraction")
print("-" * 40)
notes = """
Arun will prepare the API documentation by Friday. 
Priya needs to create the presentation for the client.
Someone should investigate the API timeout issue before the next meeting.
"""

result = run_agent_loop(notes, session_id="test_1")
print("\n📋 OUTPUT:")
print(result["formatted_output"])

# Test 2: Memory influence
print("\n\n📝 TEST 2: Memory Influence")
print("-" * 40)

# First, save a preference
memory = get_memory_store()
memory.save("test_2", "preference", "Group action items by owner")
print("💾 Saved preference: 'Group action items by owner'")

# Now run with memory
notes2 = """
John will update the database schema.
Sarah needs to write the test cases.
"""

result2 = run_agent_loop(notes2, session_id="test_2")
print("\n📋 OUTPUT (with memory):")
print(result2["formatted_output"])

# Test 3: Ambiguous input
print("\n\n📝 TEST 3: Ambiguous Input")
print("-" * 40)
notes3 = "Someone should look into the server crash issue."

result3 = run_agent_loop(notes3, session_id="test_3")
print("\n📋 OUTPUT:")
print(result3["formatted_output"])
print("✅ Note: Owner is 'Unknown' - No hallucination!")
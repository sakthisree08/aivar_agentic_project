"""
Test the fixed agent loop with harness features
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.loop import run_agent_loop

print("=" * 60)
print("🧪 TESTING FIXED AGENT LOOP")
print("=" * 60)

# Test with simple notes
notes = """
Arun will prepare the API documentation by Friday.
Priya needs to create the presentation.
Someone should investigate the API timeout issue.
"""

print("\n📝 Input Notes:")
print(notes)
print("-" * 40)

result = run_agent_loop(notes, session_id="test_fixed")

print("\n" + "=" * 60)
print("✅ TEST COMPLETE")
print(f"📊 Iterations: {result.get('iterations')}")
print(f"📋 Items: {len(result.get('action_items', []))}")
print("=" * 60)
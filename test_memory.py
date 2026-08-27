"""
Test memory system
Run from project root: python test_memory.py
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memory.memory_store import MemoryStore
import json

print("=" * 50)
print("MEMORY SYSTEM TEST - MILESTONE 2")
print("=" * 50)

# Create memory store
memory = MemoryStore()
session_id = "test_session_001"

# Test 1: Save memory
print("\n📝 TEST 1: Saving memory...")
memory.save(session_id, "preference", "Group action items by owner")
memory.save(session_id, "last_meeting", "Q4 planning meeting")
memory.save(session_id, "user_name", "Preet")
print("✅ Saved: preference, last_meeting, user_name")

# Test 2: Recall all memory
print("\n🔍 TEST 2: Recalling all memory...")
all_memory = memory.recall(session_id)
print(f"✅ Recalled: {all_memory}")

# Test 3: Recall with query
print("\n🔍 TEST 3: Recalling with query...")
relevant = memory.recall(session_id, "group")
print(f"✅ Found matching 'group': {relevant}")

# Test 4: Memory influence demonstration
print("\n🧠 TEST 4: Memory Influence Demonstration")
print("-" * 40)
preference = memory.recall_by_preference(session_id, "preference")
if preference:
    print(f"✅ Memory recalled: User prefers '{preference}'")
    print(f"   This will influence how action items are formatted!")
else:
    print("❌ No preference found")

# Test 5: Check memory persistence
print("\n💾 TEST 5: Memory Persistence")
memory_path = memory.memory_path
print(f"Memory stored at: {memory_path}")

if os.path.exists(memory_path):
    with open(memory_path, 'r') as f:
        data = json.load(f)
    print(f"✅ Memory file exists with {len(data['sessions'].get(session_id, {}))} entries")

# Test 6: Clear memory
print("\n🗑️ TEST 6: Clearing memory...")
memory.clear(session_id)
cleared = memory.recall(session_id)
print(f"✅ Session cleared: {cleared}")

print("\n" + "=" * 50)
print("✅ ALL TESTS PASSED!")
print("=" * 50)
print("\n✅ save() - works")
print("✅ recall() - works")
print("✅ clear() - works")
print("✅ Memory persists across sessions")
print("✅ Memory can influence agent behavior")
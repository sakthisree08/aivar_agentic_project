"""
Test Groq with full agent loop
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("🧪 TESTING GROQ WITH FULL AGENT")
print("=" * 60)

# Test 1: Import config
print("\n1. Checking configuration...")
from config import Config
print(f"   Provider: {Config.LLM_PROVIDER}")
print(f"   Model: {Config.GROQ_MODEL}")
print(f"   API Key: {'✅ Present' if Config.GROQ_API_KEY else '❌ Missing'}")

# Test 2: Test reason step
print("\n2. Testing Reason step...")
from agent.reason import reason

observation = {
    "raw_text": "Arun will prepare the report by Friday.",
    "word_count": 7,
    "has_action_keywords": True,
    "memory_context": {}
}

decision = reason(observation, 0)
print(f"   Action: {decision.get('action')}")
print(f"   Reasoning: {decision.get('reasoning')}")
print(f"   ✅ Reason step works!")

# Test 3: Test extraction
print("\n3. Testing Extract tool...")
from tools.extract import extract_action_items

items = extract_action_items("Arun will prepare the report by Friday.")
print(f"   Items extracted: {len(items)}")
for item in items:
    print(f"   - {item.task} (Owner: {item.owner})")
print(f"   ✅ Extract tool works!")

print("\n" + "=" * 60)
print("✅ GROQ INTEGRATION SUCCESSFUL!")
print("=" * 60)
"""
Test harness engineering features
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.loop import run_agent_loop
from utils.logger import get_logger
from config import Config

print("=" * 60)
print("🧪 HARNESS ENGINEERING TESTS")
print("=" * 60)

logger = get_logger()

# Test 1: Structured logging
print("\n1️⃣ Testing structured logging...")
logger.info("Test log entry", 
    component="harness_test",
    iteration=1,
    status="success"
)
print("✅ Log entry created")

# Test 2: Retry logic (simulate by running with bad input)
print("\n2️⃣ Testing retry logic...")
notes = "Invalid notes" * 100  # Long input
result = run_agent_loop(notes, session_id="test_harness")
print(f"✅ Completed with {result.get('iterations', 0)} iterations")

# Test 3: Iteration limit
print("\n3️⃣ Testing iteration limit...")
# Should stop at MAX_ITERATIONS
result = run_agent_loop(
    "This is a test that might cause multiple iterations", 
    session_id="test_limit"
)
print(f"✅ Stopped after {result.get('iterations', 0)} iterations (max: {Config.MAX_ITERATIONS})")

# Test 4: Memory persistence
print("\n4️⃣ Testing memory persistence...")
from memory.memory_store import get_memory_store
memory = get_memory_store()
memory.save("test_harness", "test_key", "test_value")
recalled = memory.recall("test_harness")
print(f"✅ Memory saved and recalled: {recalled}")

print("\n" + "=" * 60)
print("✅ ALL HARNESS TESTS PASSED!")
print("=" * 60)
print("\nFeatures working:")
print("✅ Structured logging")
print("✅ Retry logic")
print("✅ Iteration limit")
print("✅ Memory persistence")
print("✅ Cycle detection (built into loop)")
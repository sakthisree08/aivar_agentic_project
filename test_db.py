import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import get_db
from models import ActionItem, Priority, Status

print("=" * 50)
print("TESTING DATABASE")
print("=" * 50)

db = get_db()

# Test 1: Save meeting
print("\n📝 Test 1: Saving meeting...")
meeting_id = db.save_meeting(
    notes="Arun will prepare the report.",
    session_id="test_session",
    result="Test result"
)
print(f"✅ Meeting saved with ID: {meeting_id}")

# Test 2: Save action items
print("\n📝 Test 2: Saving action items...")
items = [
    ActionItem(
        task="Prepare the report",
        owner="Arun",
        deadline="Friday",
        priority=Priority.HIGH,
        source_text="Arun will prepare the report"
    )
]
db.save_action_items(meeting_id, items)
print(f"✅ Saved {len(items)} action items")

# Test 3: Retrieve meeting
print("\n📝 Test 3: Retrieving meeting...")
meeting = db.get_meeting(meeting_id)
print(f"✅ Retrieved: ID={meeting['id']}, Notes length={len(meeting['notes'])}")

# Test 4: Retrieve action items
print("\n📝 Test 4: Retrieving action items...")
saved_items = db.get_action_items(meeting_id)
print(f"✅ Retrieved {len(saved_items)} action items")
for item in saved_items:
    print(f"   - Task: {item['task']}, Owner: {item['owner']}")

# Test 5: Audit log
print("\n📝 Test 5: Saving audit log...")
db.save_audit_log({
    'meeting_id': meeting_id,
    'iteration': 1,
    'step': 'ACT',
    'tool': 'extract_action_items',
    'input_summary': 'Meeting notes',
    'output_summary': '1 action item extracted',
    'status': 'SUCCESS',
    'duration': 0.5
})
print("✅ Audit log saved")

print("\n📝 Test 6: Getting audit logs...")
logs = db.get_audit_logs(meeting_id)
print(f"✅ Retrieved {len(logs)} logs")

print("\n" + "=" * 50)
print("✅ DATABASE TESTS PASSED!")
print("=" * 50)
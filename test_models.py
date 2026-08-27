from models import ActionItem, Priority, Status
from datetime import datetime

print("=== Models Test ===")

# Create an action item
item = ActionItem(
    task="Write API documentation",
    owner="Arun",
    deadline="Friday",
    priority=Priority.HIGH,
    source_text="Arun will prepare the API documentation by Friday"
)

print(f"✅ Created Action Item:")
print(f"  Task: {item.task}")
print(f"  Owner: {item.owner}")
print(f"  Deadline: {item.deadline}")
print(f"  Priority: {item.priority}")
print(f"  Needs Clarification: {item.needs_clarification}")
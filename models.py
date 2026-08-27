from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class Priority(str, Enum):
    """Priority levels for action items"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNKNOWN = "unknown"

class Status(str, Enum):
    """Status of action items"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class ActionItem(BaseModel):
    """Schema for a single action item"""
    id: Optional[int] = None
    task: str = Field(..., description="The action/task description")
    owner: str = Field(default="Unknown", description="Person responsible")
    deadline: str = Field(default="Not specified", description="Deadline if mentioned")
    priority: Priority = Field(default=Priority.UNKNOWN)
    status: Status = Field(default=Status.PENDING)
    source_text: str = Field(..., description="Original text this was extracted from")
    needs_clarification: bool = Field(default=False)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    created_at: Optional[datetime] = None

class ActionItemsResult(BaseModel):
    """Result from extraction"""
    action_items: List[ActionItem]
    extracted_at: datetime = Field(default_factory=datetime.now)
    meeting_id: Optional[int] = None
    total_items: int = 0
    ambiguous_items: int = 0
    missing_owners: int = 0
    
    def __post_init__(self):
        self.total_items = len(self.action_items)
        self.ambiguous_items = sum(1 for item in self.action_items if item.needs_clarification)
        self.missing_owners = sum(1 for item in self.action_items if item.owner == "Unknown")

class MemoryItem(BaseModel):
    """Schema for memory storage"""
    session_id: str
    key: str
    value: str
    timestamp: datetime = Field(default_factory=datetime.now)

class Meeting(BaseModel):
    """Schema for meeting notes"""
    id: Optional[int] = None
    notes: str
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    processed: bool = False
    iteration_count: int = 0

class AuditLog(BaseModel):
    """Schema for audit logging"""
    timestamp: datetime = Field(default_factory=datetime.now)
    meeting_id: Optional[int] = None
    iteration: int
    step: str  # PERCEIVE, REASON, ACT, REFLECT
    tool: Optional[str] = None
    input_summary: str
    output_summary: str
    status: str  # SUCCESS, FAILED, RETRY
    error: Optional[str] = None
    duration: float = 0.0

# Request/Response models for API
class ProcessRequest(BaseModel):
    notes: str
    session_id: str = "default"

class ProcessResponse(BaseModel):
    meeting_id: int
    action_items: List[ActionItem]
    iterations: int
    status: str
    message: Optional[str] = None

class MemoryRequest(BaseModel):
    session_id: str
    key: str
    value: str

class MemoryResponse(BaseModel):
    session_id: str
    key: str
    value: str
    found: bool
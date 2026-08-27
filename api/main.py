"""
FastAPI Application - Agentic Loop API
Endpoints for processing meetings, memory, and audit
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import time
import json

from models import (
    ProcessRequest, ProcessResponse, 
    MemoryRequest, MemoryResponse,
    ActionItem, Meeting
)
from agent.loop import run_agent_loop
from memory.memory_store import get_memory_store
from database.db import get_db
from config import Config

# Create FastAPI app
app = FastAPI(
    title="Agentic Loop - Extract Action Items",
    description="Extract action items from meeting notes using Perceive → Reason → Act → Reflect",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware (for frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
memory_store = get_memory_store()
db = get_db()

# ============================================
# HEALTH CHECK
# ============================================

@app.get("/")
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Agentic Loop - Extract Action Items",
        "version": "1.0.0",
        "memory_sessions": len(memory_store.get_all_sessions()),
        "max_iterations": Config.MAX_ITERATIONS,
        "model": Config.OPENAI_MODEL
    }

# ============================================
# MEETING ENDPOINTS
# ============================================

@app.post("/meetings/process", response_model=ProcessResponse)
async def process_meeting(request: ProcessRequest):
    """
    Process meeting notes and extract action items
    
    This runs the full agentic loop:
    1. Perceive - Structure input
    2. Reason - LLM decides action
    3. Act - Execute tools
    4. Reflect - Evaluate completeness
    
    Returns extracted action items with metadata
    """
    try:
        # Run agent loop
        result = run_agent_loop(
            meeting_notes=request.notes,
            session_id=request.session_id
        )
        
        # Save to database
        meeting_id = db.save_meeting(
            notes=request.notes,
            session_id=request.session_id,
            result=json.dumps({
                "total_items": len(result.get('action_items', [])),
                "iterations": result.get('iterations', 0)
            })
        )
        
        # Save action items
        if result.get('action_items'):
            db.save_action_items(meeting_id, result['action_items'])
        
        # Save audit logs
        for log in result.get('iteration_logs', []):
            db.save_audit_log({
                'meeting_id': meeting_id,
                'iteration': log.get('iteration', 0),
                'step': log.get('decision', {}).get('action', 'unknown'),
                'tool': log.get('decision', {}).get('action', ''),
                'input_summary': 'Meeting notes processed',
                'output_summary': f"{len(result.get('action_items', []))} items extracted",
                'status': 'SUCCESS',
                'duration': log.get('duration', 0)
            })
        
        return ProcessResponse(
            meeting_id=meeting_id,
            action_items=result.get('action_items', []),
            iterations=result.get('iterations', 0),
            status="success",
            message=f"Extracted {len(result.get('action_items', []))} action items"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/meetings/{meeting_id}")
async def get_meeting(meeting_id: int):
    """Get meeting details by ID"""
    meeting = db.get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting

@app.get("/meetings/{meeting_id}/actions")
async def get_meeting_actions(meeting_id: int):
    """Get action items for a specific meeting"""
    items = db.get_action_items(meeting_id)
    if not items:
        raise HTTPException(status_code=404, detail="No action items found for this meeting")
    return {
        "meeting_id": meeting_id,
        "total": len(items),
        "action_items": items
    }

# ============================================
# MEMORY ENDPOINTS
# ============================================

@app.post("/memory/save")
async def save_memory(request: MemoryRequest):
    """
    Save information to memory
    
    Memory persists across sessions and can influence agent behavior
    """
    success = memory_store.save(request.session_id, request.key, request.value)
    if success:
        return {
            "status": "success",
            "message": f"Memory saved: {request.key} = {request.value}",
            "session_id": request.session_id
        }
    raise HTTPException(status_code=500, detail="Failed to save memory")

@app.get("/memory/recall")
async def recall_memory(
    session_id: str = Query(..., description="Session ID"),
    query: Optional[str] = Query(None, description="Optional query to filter memory")
):
    """
    Recall memory from a session
    
    If query is provided, returns matching memory entries
    Otherwise returns all memory for the session
    """
    result = memory_store.recall(session_id, query)
    return {
        "session_id": session_id,
        "query": query,
        "found": len(result) > 0,
        "memory": result
    }

@app.delete("/memory/clear")
async def clear_memory(
    session_id: str = Query(..., description="Session ID to clear")
):
    """
    Clear all memory for a session
    """
    success = memory_store.clear(session_id)
    if success:
        return {
            "status": "success",
            "message": f"Memory cleared for session: {session_id}",
            "session_id": session_id
        }
    raise HTTPException(status_code=500, detail="Failed to clear memory")

@app.get("/memory/sessions")
async def get_sessions():
    """Get all active memory sessions"""
    sessions = memory_store.get_all_sessions()
    return {
        "total_sessions": len(sessions),
        "sessions": sessions
    }

# ============================================
# AUDIT ENDPOINTS
# ============================================

@app.get("/audit")
async def get_audit_logs(
    meeting_id: Optional[int] = Query(None, description="Filter by meeting ID")
):
    """
    Get audit logs
    
    Shows all agent actions with timing and status
    """
    logs = db.get_audit_logs(meeting_id)
    return {
        "total": len(logs),
        "meeting_id": meeting_id,
        "logs": logs
    }

@app.get("/audit/meeting/{meeting_id}")
async def get_meeting_audit(meeting_id: int):
    """Get audit logs for a specific meeting"""
    logs = db.get_audit_logs(meeting_id)
    return {
        "meeting_id": meeting_id,
        "total": len(logs),
        "logs": logs
    }

# ============================================
# CONFIG ENDPOINTS
# ============================================

@app.get("/config")
async def get_config():
    """Get current configuration (sensitive info hidden)"""
    return {
        "model": Config.OPENAI_MODEL,
        "max_iterations": Config.MAX_ITERATIONS,
        "max_retries": Config.MAX_RETRIES,
        "api_host": Config.API_HOST,
        "api_port": Config.API_PORT,
        "database": Config.DATABASE_PATH,
        "memory": Config.MEMORY_PATH
    }

# ============================================
# RUN SERVER
# ============================================

if __name__ == "__main__":
    import uvicorn
    print(f"""
    🚀 Starting Agentic Loop API
    ==============================
    Host: {Config.API_HOST}
    Port: {Config.API_PORT}
    Docs: http://localhost:{Config.API_PORT}/docs
    Health: http://localhost:{Config.API_PORT}/health
    ==============================
    """)
    uvicorn.run(
        "api.main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
"""
Entry point for the application
Run with: python run.py
"""

import uvicorn
from config import Config

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 AGENTIC LOOP - EXTRACT ACTION ITEMS")
    print("=" * 60)
    print(f"📝 Use Case #2: Extract action items from meeting notes")
    print(f"🔄 Agent Pattern: ReAct + Reflection")
    print(f"🤖 LLM: {Config.OPENAI_MODEL}")
    print(f"📊 Max Iterations: {Config.MAX_ITERATIONS}")
    print("=" * 60)
    print()
    print(f"🌐 API Docs: http://localhost:{Config.API_PORT}/docs")
    print(f"📊 Health Check: http://localhost:{Config.API_PORT}/health")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    uvicorn.run(
        "api.main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
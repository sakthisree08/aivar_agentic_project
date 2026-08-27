"""
Guardrails for agent safety
- Iteration limits
- Token budget tracking
- Cycle detection
- Input/output validation
"""

from typing import List, Any
from config import Config

class Guardrails:
    """Safety guardrails for the agent"""
    
    def __init__(self):
        self.max_iterations = Config.MAX_ITERATIONS
        self.token_budget = 5000
        self.action_history = []
        self.token_usage = 0
    
    def check_iteration_limit(self, current_iteration: int) -> bool:
        """Check if iteration limit is exceeded"""
        if current_iteration >= self.max_iterations:
            return False
        return True
    
    def check_token_budget(self, estimated_tokens: int) -> bool:
        """Check if token budget is exceeded"""
        self.token_usage += estimated_tokens
        if self.token_usage > self.token_budget:
            return False
        return True
    
    def check_cycle(self, action: str) -> bool:
        """Check for repeated actions (cycle detection)"""
        self.action_history.append(action)
        if len(self.action_history) >= 3:
            last_three = self.action_history[-3:]
            if len(set(last_three)) == 1:
                return False  # Cycle detected
        return True
    
    def get_status(self) -> dict:
        """Get current guardrail status"""
        return {
            "max_iterations": self.max_iterations,
            "token_usage": self.token_usage,
            "token_budget": self.token_budget,
            "action_history": self.action_history,
            "cycles_detected": len(self.action_history) - len(set(self.action_history))
        }

# Singleton
_guardrails = None

def get_guardrails() -> Guardrails:
    global _guardrails
    if _guardrails is None:
        _guardrails = Guardrails()
    return _guardrails
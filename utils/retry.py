"""
Retry Logic with Exponential Backoff
Handles API failures, timeouts, and rate limits
"""

import time
import random
from typing import Callable, Any, Optional, Tuple
from functools import wraps
from config import Config

class RetryError(Exception):
    """Raised when all retry attempts fail"""
    pass

def exponential_backoff(attempt: int, base_delay: float = 1.0, max_delay: float = 60.0) -> float:
    """
    Calculate delay with exponential backoff and jitter
    
    Args:
        attempt: Current attempt number (0-based)
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
    
    Returns:
        Delay in seconds
    """
    delay = min(base_delay * (2 ** attempt), max_delay)
    # Add jitter (±20%)
    jitter = random.uniform(-0.2, 0.2) * delay
    return max(0, delay + jitter)

def retry_with_backoff(
    func: Callable,
    max_retries: int = None,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exceptions: Tuple = (Exception,),
    on_retry: Optional[Callable] = None
) -> Any:
    """
    Execute a function with retry and exponential backoff
    
    Args:
        func: Function to execute
        max_retries: Maximum retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
        exceptions: Tuple of exceptions to retry on
        on_retry: Callback function on retry
    
    Returns:
        Function result
    
    Raises:
        RetryError: If all retry attempts fail
    """
    if max_retries is None:
        max_retries = Config.MAX_RETRIES
    
    last_error = None
    
    for attempt in range(max_retries + 1):
        try:
            return func()
        except exceptions as e:
            last_error = e
            
            if attempt >= max_retries:
                raise RetryError(f"All {max_retries} retry attempts failed. Last error: {e}")
            
            # Calculate delay
            delay = exponential_backoff(attempt, base_delay, max_delay)
            
            if on_retry:
                on_retry(attempt + 1, max_retries, e, delay)
            
            print(f"⚠️ Retry {attempt + 1}/{max_retries} in {delay:.2f}s: {e}")
            time.sleep(delay)
    
    raise RetryError(f"Unexpected error: {last_error}")

def retry_decorator(
    max_retries: int = None,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exceptions: Tuple = (Exception,)
):
    """
    Decorator version of retry_with_backoff
    
    Usage:
        @retry_decorator(max_retries=3)
        def my_function():
            # code that might fail
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            def _call():
                return func(*args, **kwargs)
            return retry_with_backoff(
                _call,
                max_retries=max_retries,
                base_delay=base_delay,
                max_delay=max_delay,
                exceptions=exceptions
            )
        return wrapper
    return decorator

# Specific handlers for different failure modes
def handle_llm_failure(func: Callable) -> Any:
    """Handle LLM API failures with retry"""
    return retry_with_backoff(
        func,
        max_retries=Config.MAX_RETRIES,
        base_delay=2.0,
        max_delay=30.0,
        exceptions=(TimeoutError, ConnectionError, Exception)
    )

def handle_tool_failure(func: Callable) -> Any:
    """Handle tool execution failures"""
    return retry_with_backoff(
        func,
        max_retries=2,
        base_delay=0.5,
        max_delay=5.0,
        exceptions=(Exception,)
    )

def handle_memory_failure(func: Callable) -> Any:
    """Handle memory read/write failures"""
    return retry_with_backoff(
        func,
        max_retries=2,
        base_delay=0.1,
        max_delay=1.0,
        exceptions=(IOError, OSError, Exception)
    )
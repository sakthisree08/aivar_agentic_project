from config import Config

print("=== Config Test ===")
print(f"Provider: {Config.LLM_PROVIDER}")
print(f"Model: {Config.OPENAI_MODEL}")
print(f"Max Iterations: {Config.MAX_ITERATIONS}")
print(f"Max Retries: {Config.MAX_RETRIES}")
print(f"Database Path: {Config.DATABASE_PATH}")
print(f"Memory Path: {Config.MEMORY_PATH}")
print("\n✅ Config loaded successfully!")
"""
Test Groq with correct model
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("🧪 TESTING GROQ MODEL")
print("=" * 60)

print(f"Provider: {os.getenv('LLM_PROVIDER')}")
print(f"Model: {os.getenv('GROQ_MODEL')}")
print(f"API Key: {'✅ Present' if os.getenv('GROQ_API_KEY') else '❌ Missing'}")

try:
    from groq import Groq
    
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        messages=[
            {"role": "user", "content": "Say 'API works!' in exactly 3 words."}
        ],
        max_tokens=10
    )
    
    print(f"\n✅ Model works!")
    print(f"   Response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
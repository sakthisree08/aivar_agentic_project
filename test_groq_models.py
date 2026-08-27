"""
Test all possible active Groq models
"""

import os
from dotenv import load_dotenv

load_dotenv()

from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# List of models that might work
models_to_test = [
    "llama-3.1-70b-versatile",
    "llama-3.1-8b-instant",
    "llama3-70b-8192",
    "llama3-8b-8192",
    "mixtral-8x7b-32768"
]

print("Testing Groq models...")
print("=" * 40)

for model in models_to_test:
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "Say 'OK' in exactly 2 words."}
            ],
            max_tokens=5
        )
        print(f"✅ {model}: {response.choices[0].message.content}")
    except Exception as e:
        # Only show the error briefly
        error_msg = str(e)
        if "decommissioned" in error_msg:
            print(f"❌ {model}: Decommissioned")
        elif "not found" in error_msg:
            print(f"❌ {model}: Model not found")
        else:
            print(f"❌ {model}: {error_msg[:50]}...")

print("\n✅ Test complete!")
"""
Test OpenAI API Key - Updated for new library
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

print("Testing OpenAI API Key...")
print(f"API Key present: {bool(api_key)}")
print(f"API Key starts with: {api_key[:10] if api_key else 'None'}...")

if not api_key or api_key == "your-openai-api-key-here":
    print("❌ No valid API key found in .env file")
    print("   Please add your OpenAI API key to .env file")
    print("   Example: OPENAI_API_KEY=sk-proj-xxxxxxxxxxx")
    exit(1)

try:
    # Initialize client - new syntax
    client = OpenAI(api_key=api_key)
    
    # Test the API
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": "Say 'API key works!' in exactly 5 words."}
        ],
        max_tokens=20
    )
    
    print(f"✅ API Key works!")
    print(f"   Response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ API Key error: {e}")
    print("\nPossible issues:")
    print("1. Invalid API key - check your key")
    print("2. No credits in OpenAI account")
    print("3. Internet connection issue")
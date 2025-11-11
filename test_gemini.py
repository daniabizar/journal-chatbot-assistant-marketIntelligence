from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if api_key:
    print("✅ API Key loaded successfully!")
    print(f"API Key starts with: {api_key[:20]}...")
else:
    print("❌ API Key not found. Check your .env file.")
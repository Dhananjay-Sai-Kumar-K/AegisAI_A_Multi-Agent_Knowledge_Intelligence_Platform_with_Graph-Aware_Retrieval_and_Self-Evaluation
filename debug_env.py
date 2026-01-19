from dotenv import load_dotenv
import os

load_dotenv()

key = os.getenv("OPENAI_API_KEY")
print(f"Key loaded: {key is not None}")
if key:
    print(f"Key length: {len(key)}")
    print(f"Key starts with: {key[:3]}...")
else:
    print("Key is None")

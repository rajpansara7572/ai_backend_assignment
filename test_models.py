import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

for model in genai.list_models():
    if "generateContent" in model.supported_generation_methods:
        try:
            m = genai.GenerativeModel(model.name.split("/")[-1])
            res = m.generate_content("Hello")
            print(f"✅ SUCCESS: {model.name}")
            break
        except Exception as e:
            print(f"❌ FAILED {model.name}: {e}")

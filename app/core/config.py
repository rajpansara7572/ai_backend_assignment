import os
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

class Settings:
    # Read the Gemini API key from the environment
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

# Global settings instance to be used across the app
settings = Settings()

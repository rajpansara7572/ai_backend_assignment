import logging
import google.generativeai as genai
from app.core.config import settings

logger = logging.getLogger(__name__)

# Initialize the Gemini client configuration
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY is not set in the environment variables.")

def generate_text(prompt: str, model_name: str = "gemini-1.5-flash") -> str:
    """
    Reusable function to generate text using Google's Gemini API.
    Provides comprehensive exception handling for reliable integration.
    """
    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is not configured in the environment.")
        
    try:
        # Initialize the specific model
        logger.info(f"Generating text with Gemini model: {model_name}. Prompt length: {len(prompt)} characters.")
        model = genai.GenerativeModel(model_name)
        
        # Call the API
        response = model.generate_content(prompt)
        
        # Ensure we return the textual response
        logger.info("Successfully generated text from Gemini API.")
        return response.text
        
    except ValueError as ve:
        # Occurs if the response is blocked by safety settings or has no valid text parts
        logger.error(f"ValueError while extracting text from Gemini response: {ve}")
        raise RuntimeError("Failed to extract text from Gemini response due to content safety or empty response.") from ve
        
    except Exception as e:
        # Catch-all for network issues, quotas, or API changes
        logger.error(f"Unexpected error communicating with Gemini API: {e}")
        raise RuntimeError(f"An error occurred while communicating with the AI service: {e}") from e

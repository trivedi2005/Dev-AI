import os
from google import genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize the Google GenAI client using the correct SDK and model
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

PROMPT_TEMPLATE = """
You are an expert software architect. Given the user's application concept, generate a comprehensive software architecture blueprint.

Your response MUST follow this exact structure:

1. **Tech Stack & Architecture Overview**: Detail the frontend framework, backend framework, database/storage choice, and communication protocols.
2. **Project File Structure**: Provide a clean, hierarchical ASCII directory tree showing all configuration, backend, and frontend files.
3. **Core Components & Code Implementation**: Provide production-ready, clean code blocks for both the backend (FastAPI) and frontend (React) along with installation and setup instructions.

User Concept: {user_prompt}
"""

class LLMService:
    async def generate_blueprint(self, prompt_text: str) -> str:
        """
        Sends the user prompt to Gemini using the gemini-2.5-flash model 
        and returns a structured software architecture blueprint.
        """
        formatted_prompt = PROMPT_TEMPLATE.format(user_prompt=prompt_text)
        
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=formatted_prompt,
            )
            return response.text
        except Exception as e:
            raise RuntimeError(f"Failed to generate blueprint from Gemini API: {str(e)}")

# Instantiate the service object to satisfy imports from routers/generate.py
llm_service = LLMService()
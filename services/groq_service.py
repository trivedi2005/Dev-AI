import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def generate_code_with_groq(prompt: str) -> str:
    """
    Sends a prompt to Groq's LLM to generate a FastAPI application script.
    """
    system_prompt = (
        "You are an expert FastAPI developer. Generate ONLY valid, clean, production-ready Python code "
        "using FastAPI. Do NOT include any introductory or concluding text outside of the code block."
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=2048,
        )
        
        # Ensure we safely extract content as a string object
        message = completion.choices[0].message
        
        # Some SDK versions or response objects handle content differently; ensure it's a string
        if hasattr(message, "content"):
            raw_content = message.content
        elif isinstance(message, dict):
            raw_content = message.get("content", "")
        else:
            raw_content = str(message)

        if not raw_content:
            raise ValueError("Groq returned an empty response string.")
            
        return str(raw_content)

    except Exception as e:
        print(f"ERROR in generate_code_with_groq: {e}")
        raise RuntimeError(f"Groq API Generation Failed: {e}")
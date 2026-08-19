import json
from groq import Groq
from config import GROQ_API_KEY, DEFAULT_MODEL

client = Groq(api_key=GROQ_API_KEY)

def generate_code_with_groq(prompt: str) -> dict:
    system_prompt = (
        "You are an expert full-stack developer and code generator. "
        "You must output your response strictly as a valid JSON object with the following keys: "
        "'filename' (suggested file name like main.py), "
        "'code' (the clean, executable python code - ensure all newlines and quotes inside the code are properly escaped for JSON compliance), and "
        "'explanation' (a brief description of how it works)."
    )
    
    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        return json.loads(content)
        
    except Exception as e:
        return {
            "filename": "error.py",
            "code": f"# Error communicating with Groq API: {str(e)}",
            "explanation": "Failed to generate code due to an error."
        }
# generate.py
import os
import json
from groq import Groq

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an expert React architect and developer. 
Generate a comprehensive, fully functional React application based on the user's prompt. 
You MUST output your response strictly as a JSON object where keys are filenames (e.g., "package.json", "App.js", "components/Header.jsx") and values are the complete source code strings.

CRITICAL INSTRUCTIONS:
1. Always include a "package.json" file defining dependencies like "react", "react-dom", "tailwindcss", "lucide-react", and any charting or animation libraries utilized.
2. Build the app as a modular structure centered around "App.js".
3. Do NOT use external routing libraries like 'react-router-dom' or <BrowserRouter> unless explicitly requested. Instead, manage multi-view navigation using standard React state.
4. Utilize Tailwind CSS utility classes for all styling.
5. Import icons exclusively from 'lucide-react'."""

def generate_app_code(prompt: str) -> dict:
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    return json.loads(completion.choices[0].message.content)

def refine_app_code(prompt: str, existing_files: dict) -> dict:
    refine_system_prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        "You are given an existing set of project files in JSON format. "
        "Modify or expand them based on the user's refinement request. "
        "Return the updated full set of files strictly as a JSON object."
    )
    
    user_message = (
        f"Existing Files:\n{json.dumps(existing_files, indent=2)}\n\n"
        f"Refinement Request:\n{prompt}"
    )
    
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": refine_system_prompt},
            {"role": "user", "content": user_message}
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    return json.loads(completion.choices[0].message.content)

def explain_app_code(filename: str, code: str) -> str:
    prompt = f"Analyze the following React code from file '{filename}' and provide a clear, structured breakdown including: 1. Core Purpose, 2. Key Components/Hooks used, and 3. Potential Optimizations or Best Practices.\n\nCode:\n{code}"
    
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a senior React architect and code reviewer."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
    )
    return completion.choices[0].message.content

# --- Compatibility Wrappers for main.py Integration ---

def generate_multi_file_app(prompt_text: str) -> dict:
    """
    Compatibility wrapper matching main.py call. 
    Parses output into {"files": {...}, "packages": [...] } format.
    """
    raw_output = generate_app_code(prompt_text)
    
    # Extract packages from package.json if present, or fallback
    packages = ["lucide-react"]
    if "package.json" in raw_output:
        try:
            pkg_data = json.loads(raw_output["package.json"])
            if "dependencies" in pkg_data:
                packages = list(pkg_data["dependencies"].keys())
        except Exception:
            pass

    return {
        "files": raw_output,
        "packages": packages
    }

def analyze_or_refine_code(code_text: str, instruction: str = "Analyze this code") -> str:
    """
    Compatibility wrapper matching main.py call for linter, refactor, and explanation endpoints.
    """
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a senior React architect and code assistant."},
                {"role": "user", "content": f"{instruction}:\n\n{code_text}"}
            ],
            temperature=0.4,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error processing code action: {str(e)}"
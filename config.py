import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("mykey")
DEFAULT_MODEL = "llama-3.3-70b-versatile"

# Dev AI

Dev AI is a FastAPI backend for generating and working with application code using Groq's Llama 3.3 model. It can create multi-file React projects from natural-language prompts and assist with reviewing, refining, explaining, and healing code.

## Features

- Generate a React app as a set of files from a prompt
- Analyze or refine code, explain a file, and suggest fixes for project errors
- Import a project from a ZIP file and export the generated workspace
- Broadcast collaboration messages over WebSockets
- Explore the API interactively at `/docs`

## Requirements

- Python 3.9 or newer
- A Groq API key

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install fastapi uvicorn python-dotenv groq python-multipart
$env:GROQ_API_KEY = "your-groq-api-key"
uvicorn main:app --reload
```

The API is available at `http://127.0.0.1:8000`; interactive documentation is at `http://127.0.0.1:8000/docs`.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Health check |
| `POST` | `/generate` | Generate a multi-file React app from a prompt |
| `POST` | `/analyze` or `/refine` | Analyze or refine code |
| `POST` | `/explain` | Explain a source file |
| `POST` | `/heal` | Suggest fixes for code or project files |
| `POST` | `/import-files` | Import a ZIP project |
| `GET` | `/export-zip` | Download the current workspace as a ZIP |
| `WebSocket` | `/ws/collaborate` | Broadcast collaboration messages |

## Project layout

```text
main.py                 FastAPI application and API routes
routers/generate.py     Groq-powered React generation and code assistance
database.py             SQLite models for saved blueprints
services/               LLM, file, sandbox, and security helpers
```

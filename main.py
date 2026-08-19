import os
import json
import zipfile
import shutil
from fastapi import FastAPI, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from routers.generate import generate_multi_file_app, analyze_or_refine_code, explain_app_code

load_dotenv()
app = FastAPI(title="Dev AI Backend", version="1.6")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

WORKSPACE_DIR = "temp_workspace"

class GenerateRequest(BaseModel):
    prompt: str = None
    code: str = None
    filename: str = "App.jsx"
    files: dict = None

# WebSocket Connection Manager for Real-Time Collaboration
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

@app.websocket("/ws/collaborate")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            await manager.broadcast(data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/generate")
async def generate_app(req: GenerateRequest):
    try:
        result = generate_multi_file_app(req.prompt or "Create a modern React app")
        
        files = result.get("files", {})
        packages = result.get("packages", ["lucide-react"])
        
        os.makedirs(WORKSPACE_DIR, exist_ok=True)
        
        for f in os.listdir(WORKSPACE_DIR):
            p = os.path.join(WORKSPACE_DIR, f)
            if os.path.isfile(p):
                os.remove(p)
            elif os.path.isdir(p):
                shutil.rmtree(p)

        for filepath, content in files.items():
            full_path = os.path.join(WORKSPACE_DIR, filepath)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
                
        if "package.json" not in files:
            deps = {pkg: "latest" for pkg in packages}
            package_json_content = json.dumps({
                "name": "dev-ai-app",
                "private": True,
                "version": "1.0.0",
                "dependencies": { "react": "^18.2.0", "react-dom": "^18.2.0", **deps }
            }, indent=2)
            
            with open(os.path.join(WORKSPACE_DIR, "package.json"), "w", encoding="utf-8") as f:
                f.write(package_json_content)
                
            files["package.json"] = package_json_content

        return {
            "status": "success",
            "files": files,
            "packages": packages
        }
    except Exception as e:
        print(f"GENERATION ROUTE ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze")
@app.post("/refine")
async def process_code_action(req: GenerateRequest):
    try:
        analysis = analyze_or_refine_code(req.code or "", req.prompt or "Review and refine this code")
        return {"status": "success", "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/explain")
async def explain_code(req: GenerateRequest):
    try:
        explanation = explain_app_code(req.filename, req.code or "")
        return {"status": "success", "analysis": explanation}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/heal")
async def heal_code(req: GenerateRequest):
    try:
        project_context = json.dumps(req.files, indent=2) if req.files else req.code
        
        healing_prompt = (
            f"The following React project threw a runtime error.\n"
            f"Error message: {req.prompt}\n\n"
            f"Project Files:\n{project_context}\n\n"
            f"Please fix the bug completely across the project files if necessary. "
            f"You MUST output your response strictly as a JSON object where keys are filenames and values are the updated code strings."
        )
        
        response = analyze_or_refine_code(project_context, healing_prompt)
        
        cleaned = response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()

        try:
            parsed_json = json.loads(cleaned)
            if isinstance(parsed_json, dict) and len(parsed_json) > 0:
                return {"status": "success", "files": parsed_json}
        except Exception:
            pass

        return {"status": "success", "files": {req.filename: cleaned}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/import-files")
async def import_files(file: UploadFile = File(...)):
    try:
        os.makedirs(WORKSPACE_DIR, exist_ok=True)
        file_path = os.path.join(WORKSPACE_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        extracted_files = {}
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            zip_ref.extractall(WORKSPACE_DIR)
            for filename in zip_ref.namelist():
                if filename.endswith('/') or '__MACOSX' in filename:
                    continue
                full_path = os.path.join(WORKSPACE_DIR, filename)
                if os.path.isfile(full_path):
                    try:
                        with open(full_path, "r", encoding="utf-8") as f:
                            extracted_files[filename] = f.read()
                    except Exception:
                        pass
        return {"status": "success", "files": extracted_files, "packages": ["lucide-react"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/export-zip")
async def export_zip():
    os.makedirs(WORKSPACE_DIR, exist_ok=True)
    zip_path = "dev_ai_project.zip"
    shutil.make_archive(zip_path.replace('.zip', ''), 'zip', WORKSPACE_DIR)
    return FileResponse(zip_path, media_type='application/x-zip-compressed', filename="dev_ai_project.zip")

@app.get("/")
async def health_check():
    return {"status": "Running", "backend": "Dev AI Connected to Groq with WebSockets"}
from pydantic import BaseModel

class CodeGenerationRequest(BaseModel):
    prompt: str

class CodeGenerationResponse(BaseModel):
    status: str
    message: str
    code: str
    live_url: str
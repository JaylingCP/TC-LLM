import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from pydantic import BaseModel
from backend.app.services.parser import parse_document
from backend.app.services.ai import generate_test_cases

app = FastAPI(title="TC-LLM Backend")

# Data Directories
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount Static
app.mount("/static", StaticFiles(directory="backend/app/static"), name="static")
templates = Jinja2Templates(directory="backend/app/templates")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    filename: str

@app.get("/")
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"filename": file.filename, "message": "Upload successful"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze")
async def analyze_document(request: AnalyzeRequest):
    try:
        file_path = os.path.join(UPLOAD_DIR, request.filename)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
            
        # 1. Parse content
        content = parse_document(file_path)
        
        # 2. Generate Test Cases with Progress
        from fastapi.responses import StreamingResponse
        import json
        import asyncio

        async def event_generator():
            yield json.dumps({"status": "parsing", "progress": 10}) + "\n"
            await asyncio.sleep(0.5)
            
            # Reparse to get content (already done above, but just for flow)
            yield json.dumps({"status": "analyzing_images", "progress": 30}) + "\n"
            
            # Call AI
            # We can't easily stream the internal steps of `generate_test_cases` without refactoring it to be a generator too.
            # For this MVP, we will simulate progress while waiting for the AI.
            # Ideally, we would update `generate_test_cases` to yield chunks.
            
            yield json.dumps({"status": "generating_cases", "progress": 50}) + "\n"
            
            # Actual AI call
            test_cases = await generate_test_cases(content)
            
            yield json.dumps({"status": "finalizing", "progress": 90}) + "\n"
            await asyncio.sleep(0.5)
            
            yield json.dumps({"status": "complete", "progress": 100, "result": test_cases}) + "\n"

        return StreamingResponse(event_generator(), media_type="application/x-ndjson")
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

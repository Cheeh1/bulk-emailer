import shutil
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import asyncio
import glob
import os

from app.config import Config
from app.logger import EmailLogger
from app.rate_limiter import RateLimiter
from app.suppression import SuppressionManager
from app.warmup_manager import WarmupManager
from app.lead_loader import LeadLoader
from app.template_engine import TemplateEngine
from app.brevo_client import BrevoClient
from app.email_sender import EmailSender

app = FastAPI(title="Bulk Emailer API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
class SharedState:
    is_sending = False
    stats = {
        "sent": 0,
        "skipped": 0,
        "errors": 0,
        "total": 0,
        "status": "idle" # idle, sending, completed, error
    }
    
state = SharedState()

# Models
class Template(BaseModel):
    name: str
    content: str
    subject: str

class SendRequest(BaseModel):
    template_name: Optional[str] = None
    
# Initialize components helper
def get_email_sender():
    Config.validate()
    logger = EmailLogger(Config.LOG_FILE)
    
    rate_limiter = RateLimiter(
        min_delay=Config.MIN_DELAY_SECONDS,
        max_delay=Config.MAX_DELAY_SECONDS
    )
    
    suppression_manager = SuppressionManager(Config.SUPPRESSION_FILE)
    
    warmup_manager = WarmupManager(
        sent_log_file=Config.SENT_LOG_FILE,
        warmup_mode=Config.WARMUP_MODE,
        max_daily_limit=Config.DAILY_SEND_LIMIT
    )
    
    template_engine = TemplateEngine(Config.TEMPLATES_DIR)
    
    brevo_client = BrevoClient(
        api_key=Config.BREVO_API_KEY,
        from_email=Config.FROM_EMAIL,
        from_name=Config.FROM_NAME,
        reply_to=Config.REPLY_TO
    )
    
    email_sender = EmailSender(
        brevo_client=brevo_client,
        template_engine=template_engine,
        logger=logger,
        rate_limiter=rate_limiter,
        warmup_manager=warmup_manager,
        suppression_manager=suppression_manager,
        sender_name=Config.FROM_NAME,
        selected_template=None 
    )
    
    return email_sender, warmup_manager, Config.LEADS_FILE

@app.get("/")
async def read_root():
    # Serve React App
    index_path = Path("frontend/dist/index.html")
    if index_path.exists():
        return FileResponse(index_path)
    return {"status": "ok", "service": "Bulk Emailer API (Frontend not built)"}

@app.post("/api/leads")
async def upload_leads(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only .csv files are allowed")
    
    file_location = Path(Config.LEADS_FILE)
    # Ensure directory exists (Config.LEADS_FILE might be relative or absolute)
    # Assuming Config.LEADS_FILE is a full path or relative to cwd. 
    # Let's ensure the parent dir exists.
    os.makedirs(os.path.dirname(file_location), exist_ok=True)
    
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Validating leads
    try:
        loader = LeadLoader(file_location)
        # We need dependencies to validate properly (sent, suppression)
        # For quick check, we can just check if it parses.
        # But to be accurate lets use the real loader logic if possible, 
        # or simplified count.
        total = loader.count_total_leads()
        return {"message": "File uploaded successfully", "total_leads": total}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV: {str(e)}")

@app.get("/api/templates")
def list_templates():
    template_dir = Path(Config.TEMPLATES_DIR)
    if not template_dir.exists():
        return []
    
    templates = []
    # Support both .html and .txt
    for file_path in glob.glob(str(template_dir / "*")):
        if file_path.endswith(".html") or file_path.endswith(".txt"):
            name = Path(file_path).stem
            # We don't need to read content for list
            templates.append({"name": name})
    return templates

@app.get("/api/templates/{name}")
def get_template(name: str):
    # Try .html then .txt
    template_dir = Path(Config.TEMPLATES_DIR)
    file_path = template_dir / f"{name}.html"
    if not file_path.exists():
        file_path = template_dir / f"{name}.txt"
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Template not found")
    
    with open(file_path, "r") as f:
        content = f.read()
    return {"name": name, "content": content}

@app.post("/api/templates")
def save_template(template: Template):
    template_dir = Path(Config.TEMPLATES_DIR)
    template_dir.mkdir(exist_ok=True)
    
    # Save as .txt by default if it's new/existing usage, or respect extension if passed?
    # For now, let's just save as .txt if it matches existing convention, or .html if requested?
    # The UI doesn't send extension.
    # We should likely stick to .txt since the engine prefers it.
    
    file_path = template_dir / f"{template.name}.txt"
    with open(file_path, "w") as f:
        f.write(template.content)
    
    return {"message": "Template saved"}

async def send_worker(template_name: Optional[str]):
    state.is_sending = True
    state.stats["status"] = "sending"
    state.stats["sent"] = 0
    state.stats["skipped"] = 0
    state.stats["errors"] = 0
    
    try:
        email_sender, warmup_manager, leads_file = get_email_sender()
        
        # Load leads
        lead_loader = LeadLoader(leads_file)
        # Need suppression and sent lists
        # We need to access managers from email_sender or create them again. 
        # The helper creates them.
        
        sent_emails = warmup_manager.get_sent_emails()
        suppression_manager = email_sender.suppression_manager # Accessing initialized manager
        suppressed_emails = set(suppression_manager.get_all())
        
        leads, skip_reasons = lead_loader.load(sent_emails, suppressed_emails)
        state.stats["total"] = len(leads)
        
        if not leads:
            state.stats["status"] = "completed"
            state.is_sending = False
            return

        # Override template if provided
        if template_name:
             email_sender.selected_template = template_name

        # Custom send loop to update stats
        # We can't use email_sender.send_batch directly if we want real-time stats 
        # unless we modify it or callback. 
        # For now, let's replicate the loop or assume send_batch is blocking 
        # and we can't get granular updates without modifying EmailSender.
        # Modification: I will use email_sender.send_batch but will not get real-time 
        # 1-by-1 progress unless I modify email_sender.py.
        # For Phase 1, let's just run it. 
        # To get real-time stats, I should ideally modify EmailSender to accept a callback.
        # But I'll avoid modifying core logic too much.
        # Let's try to copy the logic of send_batch here for control? 
        # No, that's bad practice.
        # Let's rely on send_batch returning results at the end for now, 
        # or modify send_batch to callback. 
        # For the sake of "Premium UI", real-time is nice.
        # I'll stick to a simple synchronous call for now, but backgrounded. 
        # The User won't see progress count up one-by-one, passing "sending" status is success criteria for MVP.
        
        results = email_sender.send_batch(leads)
        
        state.stats.update(results)
        state.stats["status"] = "completed"
        
    except Exception as e:
        print(f"Error in worker: {e}")
        state.stats["error_msg"] = str(e)
        state.stats["status"] = "error"
    finally:
        state.is_sending = False

@app.post("/api/send")
def start_sending(request: SendRequest, background_tasks: BackgroundTasks):
    if state.is_sending:
        raise HTTPException(status_code=400, detail="Already sending")
    
    background_tasks.add_task(send_worker, request.template_name)
    return {"message": "Sending started in background"}

@app.get("/api/status")
def get_status():
    return state.stats

# Serve React App
# Mount assets first to avoid conflict with catch-all
if os.path.exists("frontend/dist/assets"):
    app.mount("/assets", StaticFiles(directory="frontend/dist/assets"), name="assets")

@app.get("/{full_path:path}")
async def serve_react(full_path: str):
    # API routes are already handled above due to order? 
    # FastAPI matches in order. Static mount might catch if root.
    # Actually, we should check if file exists in dist, else return index.html
    
    # Check if it matches an API route? No, API routes defined above take precedence.
    
    # If path is a file in frontend/dist, serve it
    dist_path = Path("frontend/dist") / full_path
    if dist_path.exists() and dist_path.is_file():
         return FileResponse(dist_path)
         
    # Otherwise return index.html for SPA routing
    index_path = Path("frontend/dist/index.html")
    if index_path.exists():
        return FileResponse(index_path)
        
    return {"message": "Frontend not found. Please build the frontend."}


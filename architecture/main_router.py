from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import json
import os

app = FastAPI(title="Test Planner Agent Core API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionTest(BaseModel):
    provider: str
    url: str = ""
    email: str = ""
    token: str = ""

class GeneratePlanRequest(BaseModel):
    ticketId: str
    almProvider: str
    almUrl: str
    almEmail: str
    almToken: str
    llmProvider: str
    llmUrl: str
    llmToken: str
    llmModel: str
    templatePath: str
    additionalContext: str = ""

class JiraAttachRequest(BaseModel):
    ticketId: str
    almUrl: str
    almEmail: str
    almToken: str
    filePath: str

def get_tool_path(filename):
    return os.path.join(os.path.dirname(__file__), "..", "tools", filename)

@app.post("/api/test-alm")
def api_test_alm(req: ConnectionTest):
    env = os.environ.copy()
    env["JIRA_DOMAIN"] = req.url
    env["JIRA_EMAIL"] = req.email
    env["JIRA_API_TOKEN"] = req.token
    
    script_path = get_tool_path("test_alm_connection.py")
    try:
        result = subprocess.run(["python", script_path], env=env, capture_output=True, text=True)
        if "Success" in result.stdout or "success" in result.stdout.lower():
            return {"status": "success", "message": "ALM Connection verified"}
        return {"status": "error", "message": result.stdout}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/test-llm")
def api_test_llm(req: ConnectionTest):
    env = os.environ.copy()
    env["OLLAMA_URL"] = req.url
    env["GROQ_API_KEY"] = req.token
    env["LLM_PROVIDER"] = req.provider
    
    script_path = get_tool_path("test_llm_connection.py")
    try:
        result = subprocess.run(["python", script_path], env=env, capture_output=True, text=True)
        if "Success" in result.stdout or "success" in result.stdout.lower():
            return {"status": "success", "message": f"{req.provider} Connection verified"}
        return {"status": "error", "message": result.stdout}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/generate")
def generate_plan(req: GeneratePlanRequest):
    env = os.environ.copy()
    env["JIRA_DOMAIN"] = req.almUrl
    env["JIRA_EMAIL"] = req.almEmail
    env["JIRA_API_TOKEN"] = req.almToken
    env["GROQ_API_KEY"] = req.llmToken
    env["OLLAMA_URL"] = req.llmUrl
    env["LLM_PROVIDER"] = req.llmProvider
    
    # 1. Fetch
    fetch_path = get_tool_path("fetch_alm.py")
    fetch_res = subprocess.run(["python", fetch_path, req.ticketId], env=env, capture_output=True, text=True)
    try:
        alm_data = json.loads(fetch_res.stdout)
        if alm_data.get("status") != "success":
            raise HTTPException(status_code=400, detail=alm_data.get("message", "Failed to fetch ALM"))
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"ALM Fetch Error: {str(e)}\n{fetch_res.stdout}")
         
    # 2. LLM Generate
    gen_path = get_tool_path("generate_plan.py")
    llm_input = {
        "provider": req.llmProvider,
        "model": req.llmModel,
        "ticket_id": req.ticketId,
        "jira_summary": alm_data.get("summary", ""),
        "jira_description": alm_data.get("description", ""),
        "issue_type": alm_data.get("issue_type", ""),
        "priority": alm_data.get("priority", ""),
        "status": alm_data.get("status_field", ""),
        "labels": alm_data.get("labels", ""),
        "assignee": alm_data.get("assignee", ""),
        "acceptance_criteria": alm_data.get("acceptance_criteria", ""),
        "additional_context": req.additionalContext
    }
    gen_res = subprocess.run(["python", gen_path], env=env, input=json.dumps(llm_input), capture_output=True, text=True)
    try:
        plan_data = json.loads(gen_res.stdout)
        if plan_data.get("status") != "success":
            raise HTTPException(status_code=400, detail=plan_data.get("message", "Failed to generate LLM data"))
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"LLM Error: {str(e)}\n{gen_res.stdout}")
         
    # 3. Parse docx — send config via stdin to avoid Windows arg-length issues
    parse_path = get_tool_path("parse_template.py")
    parse_input = json.dumps({
        "output_path": req.templatePath,
        "replacements": plan_data["data"]
    })
    parse_res = subprocess.run(
        ["python", parse_path],
        env=env, input=parse_input, capture_output=True, text=True
    )
    try:
        final_data = json.loads(parse_res.stdout)
        if final_data.get("status") != "success":
            raise HTTPException(status_code=500, detail="Parsing Template Failed")
            
        # Send raw dictionary to UI for proper DOM rendering
        return {"status": "success", "file": final_data.get("file"), "preview_data": plan_data["data"]}
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"Template Error: {str(e)}\n{parse_res.stdout}")

class FilePreviewRequest(BaseModel):
    filePath: str

@app.post("/api/preview-file")
async def preview_file(req: FilePreviewRequest):
    env = os.environ.copy()
    read_path = get_tool_path("read_docx.py")
    res = subprocess.run(["python", read_path, req.filePath], env=env, capture_output=True, text=True)
    try:
        return json.loads(res.stdout)
    except:
        return {"status": "error", "message": f"Read failed: {res.stdout or res.stderr}"}

@app.post("/api/attach-jira")
def attach_jira(req: JiraAttachRequest):
    env = os.environ.copy()
    env["JIRA_DOMAIN"] = req.almUrl
    env["JIRA_EMAIL"] = req.almEmail
    env["JIRA_API_TOKEN"] = req.almToken
    
    if not req.filePath or not os.path.exists(req.filePath):
        return {"status": "error", "message": f"Generated file not found at path: '{req.filePath}'. Please generate the test plan first."}
    
    script_path = get_tool_path("upload_to_jira.py")
    try:
        result = subprocess.run(
            ["python", script_path, req.ticketId, req.filePath],
            env=env, capture_output=True, text=True
        )
        raw = result.stdout.strip()
        if not raw:
            return {"status": "error", "message": f"Upload script produced no output. Stderr: {result.stderr}"}
        data = json.loads(raw)
        if data.get("status") == "success":
            return {"status": "success", "message": f"✅ Test Plan attached to {req.ticketId} successfully"}
        return {"status": "error", "message": data.get("message", "Upload failed")}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

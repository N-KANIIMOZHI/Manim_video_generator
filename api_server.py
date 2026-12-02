# import os
# import uuid
# import asyncio
# from fastapi import FastAPI, BackgroundTasks
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from pydantic import BaseModel
# from langgraph.types import Command
# from src.graph.builder import build_graph

# app = FastAPI()

# # Allow React to talk to FastAPI
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Serve videos and audio from the workspace
# app.mount("/media", StaticFiles(directory="workspace"), name="media")

# graph = build_graph()

# class StartRequest(BaseModel):
#     content: str
#     idea: str

# class ResumeRequest(BaseModel):
#     thread_id: str
#     approved: bool
#     feedback: str = ""
#     timestamp: str = ""

# @app.post("/api/start")
# async def start_pipeline(req: StartRequest):
#     thread_id = str(uuid.uuid4())
#     config = {"configurable": {"thread_id": thread_id}}
#     initial_state = {"content": req.content, "idea": req.idea, "segments": [], "current_review_index": 0}
    
#     # Run the graph until the first interrupt
#     result = graph.invoke(initial_state, config)
    
#     # Convert state to JSON serializable dict
#     return {"thread_id": thread_id, "state": result}

# @app.post("/api/resume")
# async def resume_pipeline(req: ResumeRequest):
#     config = {"configurable": {"thread_id": req.thread_id}}
    
#     resume_data = {"approved": req.approved}
#     if not req.approved:
#         resume_data["feedback"] = req.feedback
#         if req.timestamp:
#             resume_data["timestamp"] = req.timestamp
            
#     # Resume the graph until the NEXT interrupt
#     result = graph.invoke(Command(resume=resume_data), config)
    
#     return {"state": result}

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)







import os
import uuid
import traceback
import shutil
from typing import Dict, Any, Optional
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from langgraph.types import Command

from src.graph.builder import build_graph
from config.settings import PROJECT_ROOT

app = FastAPI(title="AI Video Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = os.path.join(PROJECT_ROOT, "workspace", "temp")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "workspace", "output")
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app.mount("/media", StaticFiles(directory=TEMP_DIR), name="media")
app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")

graph = build_graph()
project_store: Dict[str, Any] = {}

class StartRequest(BaseModel):
    content: str
    idea: str

class ReviewRequest(BaseModel):
    stage: str
    approved: bool
    segment_id: Optional[int] = None
    timestamp: str = ""
    feedback: str = ""

def process_graph_stream(input_data, config, project_id):
    print(f"\n[GRAPH] Starting/Resuming graph for project {project_id}...", flush=True)
    try:
        for event in graph.stream(input_data, config, stream_mode="values"):
            safe_event = dict(event)
            stage = safe_event.get("current_stage")
            
            project_store[project_id] = safe_event
            print(f"[GRAPH] Stage: {safe_event['current_stage']} | Segments: {len(safe_event.get('segments', []))}", flush=True)

        if project_store[project_id].get("final_video_path"):
            project_store[project_id]["current_stage"] = "done"
            print(f"[GRAPH] Project {project_id} COMPLETED.", flush=True)
    except Exception as e:
        print(f"\n[ERROR] Graph crashed: {e}", flush=True)
        traceback.print_exc()
        project_store[project_id] = {"error": str(e), "current_stage": "error"}

@app.post("/api/v1/projects")
async def start_project(req: StartRequest, background_tasks: BackgroundTasks):
    project_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": project_id}}
    
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    initial_state = {
        "project_id": project_id,
        "content": req.content,
        "idea": req.idea,
        "segments": [],
        "current_stage": "starting",
        "final_video_approved": False
    }
    
    project_store[project_id] = initial_state
    background_tasks.add_task(process_graph_stream, initial_state, config, project_id)
    
    return {"project_id": project_id, "status": "generating_scripts"}

@app.get("/api/v1/projects/{project_id}")
async def get_project_state(project_id: str):
    if project_id not in project_store:
        return {"current_stage": "starting", "segments": []}
    return project_store[project_id]

@app.post("/api/v1/projects/{project_id}/review")
async def submit_review(project_id: str, req: ReviewRequest, background_tasks: BackgroundTasks):
    config = {"configurable": {"thread_id": project_id}}
    print(f"\n[API] Review | Stage: {req.stage} | Approved: {req.approved} | Segment: {req.segment_id}", flush=True)
    
    resume_data = {
        "stage": req.stage,
        "approved": req.approved,
        "feedback": req.feedback,
        "segment_id": req.segment_id,
        "timestamp": req.timestamp
    }

    background_tasks.add_task(process_graph_stream, Command(resume=resume_data), config, project_id)
    return {"status": "processing"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
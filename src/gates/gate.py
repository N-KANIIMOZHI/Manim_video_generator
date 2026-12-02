from langgraph.types import interrupt
from src.state.models import PipelineState

def script_review_gate(state: PipelineState) -> dict:
    # Check if all are approved
    if all(seg["script_approved"] for seg in state["segments"]):
        return {"current_stage": "generating_audio"}
        
    # Find the first unapproved segment
    unapproved = next((s for s in state["segments"] if not s["script_approved"]), None)
    decision = interrupt({"stage": "script", "segment": unapproved})
    
    # Update based on decision (this logic will be handled by API resume)
    return {"segments": state["segments"]} 
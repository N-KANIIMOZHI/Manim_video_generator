# import json
# from langgraph.types import interrupt
# from src.state.models import PipelineState
# from src.services.llm import chat

# def video_review(state: PipelineState) -> dict:
#     idx = state["current_review_index"]
#     segments = state["segments"]
    
#     if idx >= len(segments):
#         return {"current_stage": "final_render"}
    
#     seg = segments[idx]
    
#     # Pause and show the video path
#     decision = interrupt({
#         "segment_id": seg["segment_id"],
#         "video_path": seg["video_path"],
#         "review_type": "video",
#     })
    
#     if decision["approved"]:
#         return {"segments": segments, "current_review_index": idx + 1}
#     else:
#         # If rejected, clear the video and code, and ask LLM to fix the code
#         feedback = decision.get("feedback", "")
#         print(f"Fixing Manim code based on timestamped feedback: '{feedback}'...")
        
#         fix_prompt = f"""The user rejected the Manim animation. 
# Timestamped Feedback: {feedback}
# Original Code:
# {seg['manim_code']}

# Rewrite the Manim code to fix the issues. Output ONLY Python code.
# """
#         new_code = chat("gemma4:26b", fix_prompt)
#         new_code = new_code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
        
#         seg["manim_code"] = new_code
#         seg["video_path"] = None # Force re-render
#         return {"segments": segments}




from langgraph.types import interrupt
from src.state.models import PipelineState

def video_review(state: PipelineState) -> dict:
    segments = state["segments"]
    
    # If already approved and moving on
    if state.get("current_stage") == "generating_code":
        return state
        
    if all(seg.get("video_approved") for seg in segments):
        return {"current_stage": "finalizing"}

    decision = interrupt({"stage": "video"})
    seg_id = decision.get("segment_id")
    is_approved = decision.get("approved")
    feedback = decision.get("feedback", "")
    
    updated_segments = []
    
    if seg_id is None and is_approved:
        print("[GATE] Approving ALL video segments. Moving to final render.")
        for seg in segments:
            new_seg = dict(seg)
            new_seg["video_approved"] = True
            updated_segments.append(new_seg)
        return {"segments": updated_segments, "current_stage": "finalizing"}
        
    else:
        print(f"[GATE] Fixing specific video segment: {seg_id}")
        for seg in segments:
            new_seg = dict(seg)
            if new_seg["segment_id"] == seg_id:
                if is_approved:
                    new_seg["video_approved"] = True
                else:
                    # SAVE FEEDBACK so the manim coder can use it
                    new_seg["feedback"] = feedback 
                    new_seg["video_approved"] = False
                    new_seg["video_path"] = None 
                    new_seg["manim_code"] = None 
            updated_segments.append(new_seg)
            
        # Route directly to CODE GENERATION, not audio
        return {"segments": updated_segments, "current_stage": "generating_code"}
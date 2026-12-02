import re
from langgraph.types import interrupt
from src.state.models import PipelineState

def global_review(state: PipelineState) -> dict:
    if not state.get("final_video_path"):
        return {"current_stage": "final_render"}
        
    # Pause the pipeline and hand the final video to you
    decision = interrupt({
        "review_type": "global",
        "video_path": state["final_video_path"],
        "segments": state["segments"]
    })
    
    if decision["approved"]:
        return {"current_stage": "END"}
        
    # If rejected, we need to parse the timestamp and feedback
    feedback = decision.get("feedback", "")
    timestamp_str = decision.get("timestamp", "00:00") # e.g., "01:15"
    
    # Convert "01:15" to seconds (75 seconds)
    try:
        parts = timestamp_str.split(":")
        if len(parts) == 2:
            time_sec = int(parts[0]) * 60 + int(parts[1])
        else:
            time_sec = int(parts[0])
    except:
        time_sec = 0
        
    # Map the timestamp to the specific segment
    # (Assuming each segment is roughly equal length)
    num_segments = len(state["segments"])
    # We will do a rough math estimation. In a perfect system, we'd use ffprobe on each segment.
    # For now, let's divide total time by segments.
    segment_index = min(int((time_sec / 60) * num_segments), num_segments - 1)
    
    # We inject the feedback into the specific segment and reset its paths
    # So it forces the graph to re-generate audio and video for this one segment.
    seg = state["segments"][segment_index]
    seg["feedback"] = f"User feedback at {timestamp_str}: {feedback}"
    seg["approved"] = False
    seg["audio_path"] = None
    seg["video_path"] = None
    seg["manim_code"] = None
    
    print(f"Targeting Segment {seg['segment_id']} for regeneration based on timestamp {timestamp_str}.")
     
    # Route back to script_review for this segment
    return {"segments": state["segments"], "current_review_index": segment_index, "current_stage": "script_review"}
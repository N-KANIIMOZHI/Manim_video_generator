# import os
# from src.services.tts import synthesize
# from src.state.models import PipelineState
# from config.settings import PROJECT_ROOT

# def audio_gen(state: PipelineState) -> dict:
#     segments = state["segments"]
#     audio_dir = os.path.join(PROJECT_ROOT, "workspace", "audio")
#     os.makedirs(audio_dir, exist_ok=True)
    
#     for seg in segments:
#         if not seg["audio_path"]:
#             out = os.path.join(audio_dir, f"seg_{seg['segment_id']}.wav")
#             synthesize(seg["narration"], out)
#             seg["audio_path"] = out
#     return {"segments": segments}





# import os
# from src.services.tts import synthesize
# from src.state.models import PipelineState
# from config.settings import PROJECT_ROOT

# def audio_gen(state: PipelineState) -> dict:
#     print("\n[NODE] Starting Audio Generation...", flush=True)
#     segments = state["segments"]
#     temp_dir = os.path.join(PROJECT_ROOT, "workspace", "temp")
#     os.makedirs(temp_dir, exist_ok=True)
    
#     project_id = state.get("project_id", "unknown")
    
#     for seg in segments:
#         if not seg.get("audio_path"):
#             out = os.path.join(temp_dir, f"{project_id}_seg_{seg['segment_id']}.wav")
#             print(f"  -> Generating audio for Segment {seg['segment_id']}...", flush=True)
#             synthesize(seg["narration"], out)
#             seg["audio_path"] = out
#             print(f"  -> Audio saved to {out}", flush=True)
            
#     return {"segments": segments}



import os
from src.services.tts import synthesize
from src.state.models import PipelineState
from config.settings import PROJECT_ROOT

def audio_gen(state: PipelineState) -> dict:
    print("\n[NODE] Starting Audio Generation...", flush=True)
    segments = state["segments"]
    temp_dir = os.path.join(PROJECT_ROOT, "workspace", "temp")
    os.makedirs(temp_dir, exist_ok=True)
    
    project_id = state.get("project_id", "unknown")
    
    for seg in segments:
        if not seg.get("audio_path"):
            out = os.path.join(temp_dir, f"{project_id}_seg_{seg['segment_id']}.wav")
            print(f"  -> Generating audio for Segment {seg['segment_id']}...", flush=True)
            print(f"     Text: {seg['narration'][:80]}...", flush=True) 
            
            synthesize(seg["narration"], out)
            seg["audio_path"] = out
            print(f"  -> Audio saved to {out}", flush=True)
            
    return {"segments": segments, "current_stage": "audio_review"}
# import json
# import os
# from src.services.llm import chat
# from src.state.models import PipelineState
# from config.settings import PROJECT_ROOT

# def script_gen(state: PipelineState) -> dict:
#     prompt_path = os.path.join(PROJECT_ROOT, "config", "prompts", "script_gen.txt")
#     with open(prompt_path) as f:
#         template = f.read()
        
#     prompt = template.format(content=state["content"], idea=state["idea"])
#     raw = chat("gemma4:26b", prompt)
#     raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
#     segments_data = json.loads(raw)
    
#     segments = [
#         {
#             "segment_id": s["segment_id"],
#             "narration": s["narration"],
#             "visual_desc": s["visual_desc"],
#             "label": s.get("label", "Topic"),  # <--- ADD THIS LINE
#             "approved": False,
#             "feedback": "",
#             "audio_path": None,
#             "video_path": None,
#             "manim_code": None,
#         }
#         for s in segments_data
#     ]
#     return {"segments": segments, "current_review_index": 0, "current_stage": "script_review"}




import json
import os
from src.services.llm import chat
from src.state.models import PipelineState
from config.settings import PROJECT_ROOT, MODELS

def script_gen(state: PipelineState) -> dict:
    print("\n[NODE] Starting Script Generation...", flush=True)
    prompt_path = os.path.join(PROJECT_ROOT, "config", "prompts", "script_gen.txt")
    with open(prompt_path) as f:
        template = f.read()
        
    prompt = template.format(content=state["content"], idea=state["idea"])
    
    model_name = MODELS["script_writer"]
    print(f"  -> Using {model_name} for script generation...", flush=True)
    
    raw = chat(model_name, prompt)
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    
    try:
        segments_data = json.loads(raw)
    except json.JSONDecodeError:
        print("Failed to parse JSON. Raw output:", raw)
        raise
        
    segments = [
        {
            "segment_id": s["segment_id"],
            "narration": s["narration"],
            "visual_desc": s["visual_desc"],
            "label": s.get("label", "Science"),
            "script_approved": False,
            "audio_approved": False,
            "video_approved": False,
            "audio_path": None,
            "video_path": None,
            "manim_code": None,
        }
        for s in segments_data
    ]
    return {"segments": segments, "current_stage": "script_review"}
# from langgraph.types import interrupt
# from src.state.models import PipelineState

# def audio_review(state: PipelineState) -> dict:
#     idx = state["current_review_index"]
#     segments = state["segments"]
    
#     if idx >= len(segments):
#         return {"current_stage": "manim_code_gen"}
    
#     seg = segments[idx]
    
#     # Pause and show the audio path
#     decision = interrupt({
#         "segment_id": seg["segment_id"],
#         "audio_path": seg["audio_path"],
#         "review_type": "audio",
#     })
    
#     if decision["approved"]:
#         return {"segments": segments, "current_review_index": idx + 1}
#     else:
#         # Clear the audio path so the next step regenerates it
#         seg["audio_path"] = None
#         seg["feedback"] = decision.get("feedback", "")
#         return {"segments": segments}




from langgraph.types import interrupt
from src.state.models import PipelineState
import json
from src.services.llm import chat
from config.settings import MODELS

def audio_review(state: PipelineState) -> dict:
    segments = state["segments"]
    
    if state.get("current_stage") == "generating_code":
        return state

    decision = interrupt({"stage": "audio"})
    
    seg_id = decision.get("segment_id")
    is_approved = decision.get("approved")
    feedback = decision.get("feedback", "")
    
    updated_segments = []
    
    if seg_id is None and is_approved:
        print("[GATE] Approving ALL audio segments. Moving to code generation.")
        for seg in segments:
            new_seg = dict(seg)
            new_seg["audio_approved"] = True
            updated_segments.append(new_seg)
        return {"segments": updated_segments, "current_stage": "generating_code"}
        
    else:
        print(f"[GATE] Fixing specific audio segment: {seg_id}")
        for seg in segments:
            new_seg = dict(seg)
            if new_seg["segment_id"] == seg_id:
                if is_approved:
                    new_seg["audio_approved"] = True
                else:
                    if feedback:
                        print(f"  -> Asking LLM to update audio script with: '{feedback}'")
                        fix_prompt = f"""The user wants to change the narration for this audio.
                        Current Narration: {new_seg['narration']}
                        User Feedback: {feedback}
                        Output ONLY valid JSON: {{"narration": "..."}}"""
                        
                        raw = chat(MODELS["feedback_agent"], fix_prompt)
                        raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                        try:
                            revised = json.loads(raw)
                            new_seg["narration"] = revised.get("narration", new_seg["narration"])
                        except:
                            print("  -> Failed to parse LLM revision.")
                    
                    new_seg["audio_approved"] = False
                    new_seg["audio_path"] = None 
            updated_segments.append(new_seg)
            
        # ROUTE BACK TO AUDIO_GEN SO IT REGENERATES
        return {"segments": updated_segments, "current_stage": "generating_audio"}
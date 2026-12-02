# # # import json
# # # from langgraph.types import interrupt
# # # from src.state.models import PipelineState
# # # from src.services.llm import chat

# # # def script_review(state: PipelineState) -> dict:
# # #     idx = state["current_review_index"]
# # #     segments = state["segments"]
    
# # #     if idx >= len(segments):
# # #         return {"current_stage": "audio_gen"}
    
# # #     seg = segments[idx]
    
# # #     # 1. Pause for review
# # #     decision = interrupt({
# # #         "segment_id": seg["segment_id"],
# # #         "narration": seg["narration"],
# # #         "visual_desc": seg["visual_desc"],
# # #         "review_type": "script",
# # #     })
    
# # #     # 2. If approved, move on
# # #     if decision["approved"]:
# # #         seg["approved"] = True
# # #         return {"segments": segments, "current_review_index": idx + 1}
    
# # #     # 3. If rejected, call the LLM to fix it based on your feedback
# # #     feedback = decision.get("feedback", "")
# # #     print(f"Revising script based on feedback: '{feedback}'...")
    
# # #     fix_prompt = f"""You are a  educator. Rewrite this segment based on the user's feedback.
# # # Current Narration: {seg['narration']}
# # # Current Visual: {seg['visual_desc']}
# # # User Feedback: {feedback}

# # # Output ONLY valid JSON: {{"narration": "...", "visual_desc": "..."}}
# # # """
# # #     raw = chat("gemma4:26b", fix_prompt)
# # #     raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    
# # #     try:
# # #         revised = json.loads(raw)
# # #         seg["narration"] = revised.get("narration", seg["narration"])
# # #         seg["visual_desc"] = revised.get("visual_desc", seg["visual_desc"])
# # #     except:
# # #         print("Failed to parse LLM response. Keeping old script.")
        
# # #     seg["feedback"] = feedback
# # #     return {"segments": segments} # Stay on the same index to review again

# # from langgraph.types import interrupt
# # from src.state.models import PipelineState
# # import json
# # from src.services.llm import chat

# # def script_review(state: PipelineState) -> dict:
# #     segments = state["segments"]
    
# #     # If all segments are approved, move to audio generation
# #     if segments and all(seg.get("script_approved") for seg in segments):
# #         return {"current_stage": "generating_audio"}

# #     # Pause and wait for frontend feedback
# #     decision = interrupt({"stage": "script"})
    
# #     if decision.get("approved"):
# #         # Mark the specific segment as approved
# #         seg_id = decision.get("segment_id")
# #         for seg in segments:
# #             if seg["segment_id"] == seg_id:
# #                 seg["script_approved"] = True
# #                 break
# #     else:
# #         # Regenerate the specific segment with feedback
# #         seg_id = decision.get("segment_id")
# #         feedback = decision.get("feedback", "")
        
# #         for seg in segments:
# #             if seg["segment_id"] == seg_id:
# #                 fix_prompt = f"""You are a science educator. Rewrite this segment based on the user's feedback.
# # Current Narration: {seg['narration']}
# # Current Visual: {seg['visual_desc']}
# # User Feedback: {feedback}

# # Output ONLY valid JSON: {{"narration": "...", "visual_desc": "..."}}
# # """
# #                 raw = chat("gemma4:26b", fix_prompt)
# #                 raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
# #                 try:
# #                     revised = json.loads(raw)
# #                     seg["narration"] = revised.get("narration", seg["narration"])
# #                     seg["visual_desc"] = revised.get("visual_desc", seg["visual_desc"])
# #                 except:
# #                     print("Failed to parse LLM revision.")
# #                 seg["script_approved"] = False
# #                 break
                
# #     return {"segments": segments, "current_stage": "script_review"}

# from langgraph.types import interrupt
# from src.state.models import PipelineState
# import json
# from src.services.llm import chat

# def script_review(state: PipelineState) -> dict:
#     segments = state["segments"]
    
#     if state.get("current_stage") == "generating_audio":
#         return state

#     decision = interrupt({"stage": "script"})
    
#     seg_id = decision.get("segment_id")
#     is_approved = decision.get("approved")
#     feedback = decision.get("feedback", "")
    
#     updated_segments = []
    
#     if seg_id is None and is_approved:
#         print("[GATE] Approving ALL script segments. Moving to audio generation.")
#         for seg in segments:
#             new_seg = dict(seg)
#             new_seg["script_approved"] = True
#             updated_segments.append(new_seg)
#         return {"segments": updated_segments, "current_stage": "generating_audio"}
        
#     else:
#         print(f"[GATE] Fixing specific script segment: {seg_id}")
#         for seg in segments:
#             new_seg = dict(seg)
#             if new_seg["segment_id"] == seg_id:
#                 if is_approved:
#                     new_seg["script_approved"] = True
#                 else:
#                     fix_prompt = f"""Rewrite this segment based on feedback: "{feedback}"
#                     Current: {new_seg['narration']}
#                     Output JSON: {{"narration": "...", "visual_desc": "..."}}"""
#                     raw = chat("gemma4:26b", fix_prompt)
#                     raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
#                     try:
#                         revised = json.loads(raw)
#                         new_seg["narration"] = revised.get("narration", new_seg["narration"])
#                         new_seg["visual_desc"] = revised.get("visual_desc", new_seg["visual_desc"])
#                     except:
#                         pass
#                     new_seg["script_approved"] = False
#             updated_segments.append(new_seg)
            
#         return {"segments": updated_segments, "current_stage": "script_review"}




from langgraph.types import interrupt
from src.state.models import PipelineState
import json
from src.services.llm import chat
from config.settings import MODELS

def script_review(state: PipelineState) -> dict:
    segments = state["segments"]
    
    if state.get("current_stage") == "generating_audio":
        return state

    decision = interrupt({"stage": "script"})
    seg_id = decision.get("segment_id")
    is_approved = decision.get("approved")
    feedback = decision.get("feedback", "")
    
    updated_segments = []
    model_name = MODELS["feedback_agent"]
    
    if seg_id is None and is_approved:
        print("[GATE] Approving ALL script segments. Moving to audio generation.")
        for seg in segments:
            new_seg = dict(seg)
            new_seg["script_approved"] = True
            updated_segments.append(new_seg)
        return {"segments": updated_segments, "current_stage": "generating_audio"}
        
    else:
        print(f"[GATE] Fixing specific script segment: {seg_id} using {model_name}")
        for seg in segments:
            new_seg = dict(seg)
            if new_seg["segment_id"] == seg_id:
                if is_approved:
                    new_seg["script_approved"] = True
                else:
                    fix_prompt = f"""Rewrite this segment based on feedback: "{feedback}"
                    Current: {new_seg['narration']}
                    Output JSON: {{"narration": "...", "visual_desc": "..."}}"""
                    
                    raw = chat(model_name, fix_prompt)
                    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                    try:
                        revised = json.loads(raw)
                        new_seg["narration"] = revised.get("narration", new_seg["narration"])
                        new_seg["visual_desc"] = revised.get("visual_desc", new_seg["visual_desc"])
                    except:
                        pass
                    new_seg["script_approved"] = False
            updated_segments.append(new_seg)
            
        return {"segments": updated_segments, "current_stage": "script_review"}
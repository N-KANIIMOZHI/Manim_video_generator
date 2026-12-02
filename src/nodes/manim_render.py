# # import os
# # import re
# # from src.services.llm import chat
# # from src.services.manim_client import render
# # from src.state.models import PipelineState
# # from config.settings import PROJECT_ROOT

# # def manim_render(state: PipelineState) -> dict:
# #     segments = state["segments"]
# #     video_dir = os.path.join(PROJECT_ROOT, "workspace", "video")
# #     os.makedirs(video_dir, exist_ok=True)
    
# #     for seg in segments:
# #         if seg.get("video_path"):
# #             continue
            
# #         code = seg["manim_code"]
# #         max_retries = 4 # Increased retries
        
# #         for attempt in range(max_retries + 1):
# #             # 1. Force the class name to be GeneratedScene
# #             code = re.sub(r'class\s+\w+\(Scene\):', 'class GeneratedScene(Scene):', code)
            
# #             # 2. Auto-fix known Manim hallucination bugs
# #             code = code.replace("CYAN", "TEAL") 
# #             code = re.sub(r'self\.wait\(\s*0(\.0+)?\s*\)', 'self.wait(0.1)', code) # Fix 0-second waits
            
# #             code_path = os.path.join(video_dir, f"scene_{seg['segment_id']}.py")
# #             with open(code_path, "w") as f:
# #                 f.write(code)
            
# #             print(f"Rendering segment {seg['segment_id']} (attempt {attempt+1})...")
# #             success, result = render(code_path, "GeneratedScene", quality="low")
            
# #             if success:
# #                 seg["video_path"] = result
# #                 seg["manim_code"] = code
# #                 break
# #             else:
# #                 print(f"Render failed. Error snippet:\n{result[-1000:]}")
# #                 if attempt < max_retries:
# #                     print("Asking local LLM to fix the code...")
# #                     fix_prompt = f"""The following Manim code failed to render. 
# # Here is the exact error message:
# # {result[-1500:]}

# # Please fix the code and output ONLY the corrected Python code. 
# # Remember:
# # - Class name MUST be GeneratedScene.
# # - ONLY use standard colors: RED, BLUE, YELLOW, GREEN, WHITE, GREY, PURPLE. Do NOT use CYAN.
# # - Do NOT use `.point_at()` on Arcs or VGroups.
# # - Do NOT use `self.wait(0)`. Use `self.wait(0.1)`.

# # Here is the original code:
# # {code}
# # """
# #                     code = chat("gemma4:26b", fix_prompt)
# #                     code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
# #                 else:
# #                     raise RuntimeError(f"Failed to render segment {seg['segment_id']} after {max_retries} retries.")
                    
# #     return {"segments": segments}



# import os
# import re
# import shutil
# from src.services.llm import chat
# from src.services.manim_client import render
# from src.state.models import PipelineState
# from config.settings import PROJECT_ROOT

# def manim_render(state: PipelineState) -> dict:
#     print("\n[NODE] Starting Manim Rendering...", flush=True)
#     segments = state["segments"]
#     video_dir = os.path.join(PROJECT_ROOT, "workspace", "video")
#     temp_dir = os.path.join(PROJECT_ROOT, "workspace", "temp")
#     os.makedirs(video_dir, exist_ok=True)
#     os.makedirs(temp_dir, exist_ok=True)
    
#     project_id = state.get("project_id", "unknown")
    
#     for seg in segments:
#         if seg.get("video_path"):
#             continue
            
#         code = seg["manim_code"]
#         max_retries = 3
        
#         for attempt in range(max_retries + 1):
#             code = re.sub(r'class\s+\w+\(Scene\):', 'class GeneratedScene(Scene):', code)
            
#             code_path = os.path.join(video_dir, f"scene_{seg['segment_id']}.py")
#             with open(code_path, "w") as f:
#                 f.write(code)
            
#             print(f"  -> Rendering Segment {seg['segment_id']} (Attempt {attempt+1}/{max_retries+1})...", flush=True)
#             success, result_path = render(code_path, "GeneratedScene", quality="low")
            
#             if success:
#                 # FORCE THE FILE TO BE IN THE TEMP DIRECTORY WITH THE EXACT NAME
#                 target_mp4 = os.path.join(temp_dir, f"{project_id}_seg_{seg['segment_id']}.mp4")
                
#                 # If the file already exists, remove it
#                 if os.path.exists(target_mp4):
#                     os.remove(target_mp4)
                    
#                 # Move and rename the rendered file to the temp folder
#                 shutil.move(result_path, target_mp4)
                
#                 seg["video_path"] = target_mp4
#                 seg["manim_code"] = code
#                 print(f"  -> Segment {seg['segment_id']} rendered successfully to {target_mp4}!", flush=True)
#                 break
#             else:
#                 print(f"  -> Render failed for Segment {seg['segment_id']}. Error: {result_path[-200:]}", flush=True)
#                 if attempt < max_retries:
#                     print(f"  -> Asking LLM to fix code...", flush=True)
#                     fix_prompt = f"""The following Manim code failed to render. 
#                     Error: {result_path[-1000:]}
#                     Fix it and output ONLY Python code. Class must be GeneratedScene."""
#                     code = chat("gemma4:26b", fix_prompt)
#                     code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
#                 else:
#                     raise RuntimeError(f"Failed to render segment {seg['segment_id']} after {max_retries} retries.")
                    
#     return {"segments": segments}




import os
import re
import shutil
from src.services.llm import chat
from src.services.manim_client import render
from src.state.models import PipelineState
from config.settings import PROJECT_ROOT, MODELS

def manim_render(state: PipelineState) -> dict:
    print("\n[NODE] Starting Manim Rendering...", flush=True)
    segments = state["segments"]
    video_dir = os.path.join(PROJECT_ROOT, "workspace", "video")
    temp_dir = os.path.join(PROJECT_ROOT, "workspace", "temp")
    os.makedirs(video_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)
    
    project_id = state.get("project_id", "unknown")
    model_name = MODELS["manim_coder"]
    
    for seg in segments:
        if seg.get("video_path"):
            continue
            
        code = seg["manim_code"]
        max_retries = 3
        
        for attempt in range(max_retries + 1):
            code = re.sub(r'class\s+\w+\(Scene\):', 'class GeneratedScene(Scene):', code)
            
            code_path = os.path.join(video_dir, f"scene_{seg['segment_id']}.py")
            with open(code_path, "w") as f:
                f.write(code)
            
            print(f"  -> Rendering Segment {seg['segment_id']} (Attempt {attempt+1}/{max_retries+1})...", flush=True)
            success, result_path = render(code_path, "GeneratedScene", quality="low")
            
            if success:
                target_mp4 = os.path.join(temp_dir, f"{project_id}_seg_{seg['segment_id']}.mp4")
                
                if os.path.exists(target_mp4):
                    os.remove(target_mp4)
                    
                shutil.move(result_path, target_mp4)
                
                seg["video_path"] = target_mp4
                seg["manim_code"] = code
                print(f"  -> Segment {seg['segment_id']} rendered successfully!", flush=True)
                break
            else:
                print(f"  -> Render failed for Segment {seg['segment_id']}. Error: {result_path[-200:]}", flush=True)
                if attempt < max_retries:
                    print(f"  -> Asking {model_name} to fix code...", flush=True)
                    fix_prompt = f"""The following Manim code failed to render. 
                    Error: {result_path[-1000:]}
                    Fix it and output ONLY Python code. Class must be GeneratedScene."""
                    
                    code = chat(model_name, fix_prompt)
                    code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
                else:
                    raise RuntimeError(f"Failed to render segment {seg['segment_id']} after {max_retries} retries.")
                    
    # EXPLICITLY MOVE TO VIDEO REVIEW AFTER ALL RENDER
    return {"segments": segments, "current_stage": "video_review"}
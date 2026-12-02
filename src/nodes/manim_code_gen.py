# # import os
# # import subprocess
# # from src.services.llm import chat
# # from src.state.models import PipelineState
# # from config.settings import PROJECT_ROOT

# # def get_audio_duration(path: str) -> float:
# #     out = subprocess.run(
# #         ["ffprobe", "-v", "error", "-show_entries", "format=duration",
# #          "-of", "default=noprint_wrappers=1:nokey=1", path],
# #         capture_output=True, text=True
# #     )
# #     return float(out.stdout.strip())

# # def manim_code_gen(state: PipelineState) -> dict:
# #     prompt_path = os.path.join(PROJECT_ROOT, "config", "prompts", "manim_code_gen.txt")
# #     with open(prompt_path) as f:
# #         template = f.read()
        
# #     segments = state["segments"]
# #     video_dir = os.path.join(PROJECT_ROOT, "workspace", "video")
# #     os.makedirs(video_dir, exist_ok=True)
    
# #     for seg in segments:
# #         if not seg.get("manim_code"):
# #             duration = get_audio_duration(seg["audio_path"])
# #             prompt = template.format(
# #                 duration=round(duration, 1),
# #                 visual_desc=seg["visual_desc"],
# #                 narration=seg["narration"],
# #             )
            
# #             # Use the local model
# #             code = chat("gemma4:26b", prompt)
            
# #             # Clean markdown
# #             code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
            
# #             # Safety check against "Hello, Manim!"
# #             if "Hello, Manim" in code or len(code) < 200:
# #                 print("LLM hallucinated a basic example. Regenerating...")
# #                 code = chat("gemma4:26b", prompt + "\n\nWARNING: Your previous generation was a generic 'Hello Manim' example. DO NOT DO THAT. Follow the visual description strictly.")
# #                 code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()

# #             seg["manim_code"] = code
# #     return {"segments": segments}

# import os
# import subprocess
# from src.services.llm import chat
# from src.state.models import PipelineState
# from config.settings import PROJECT_ROOT

# def get_audio_duration(path: str) -> float:
#     out = subprocess.run(
#         ["ffprobe", "-v", "error", "-show_entries", "format=duration",
#          "-of", "default=noprint_wrappers=1:nokey=1", path],
#         capture_output=True, text=True
#     )
#     return float(out.stdout.strip())

# def manim_code_gen(state: PipelineState) -> dict:
#     print("\n[NODE] Starting Manim Code Generation...", flush=True)
#     prompt_path = os.path.join(PROJECT_ROOT, "config", "prompts", "manim_code_gen.txt")
#     with open(prompt_path) as f:
#         template = f.read()
        
#     segments = state["segments"]
#     video_dir = os.path.join(PROJECT_ROOT, "workspace", "video")
#     os.makedirs(video_dir, exist_ok=True)
    
#     for seg in segments:
#         if not seg.get("manim_code"):
#             print(f"  -> Asking LLM to write code for Segment {seg['segment_id']}...", flush=True)
#             duration = get_audio_duration(seg["audio_path"])
#             prompt = template.format(
#                 duration=round(duration, 1),
#                 visual_desc=seg["visual_desc"],
#                 narration=seg["narration"],
#                 label=seg.get("label", "Science")
#             )
            
#             code = chat("gemma4:26b", prompt)
#             code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
            
#             if "Hello, Manim" in code or len(code) < 200:
#                 print(f"  -> [Warning] Hallucination detected for Seg {seg['segment_id']}, retrying...", flush=True)
#                 code = chat("gemma4:26b", prompt + "\n\nWARNING: DO NOT write 'Hello Manim'. Follow the visual strictly.")
#                 code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()

#             seg["manim_code"] = code
#             print(f"  -> Code generated for Segment {seg['segment_id']}.", flush=True)
            
#     return {"segments": segments}





import os
import subprocess
from src.services.llm import chat
from src.state.models import PipelineState
from config.settings import PROJECT_ROOT, MODELS

def get_audio_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True
    )
    return float(out.stdout.strip())

def manim_code_gen(state: PipelineState) -> dict:
    print("\n[NODE] Starting Manim Code Generation...", flush=True)
    prompt_path = os.path.join(PROJECT_ROOT, "config", "prompts", "manim_code_gen.txt")
    with open(prompt_path) as f:
        template = f.read()
        
    segments = state["segments"]
    video_dir = os.path.join(PROJECT_ROOT, "workspace", "video")
    os.makedirs(video_dir, exist_ok=True)
    
    model_name = MODELS["manim_coder"]
    
    for seg in segments:
        if not seg.get("manim_code"):
            print(f"  -> Asking {model_name} to write code for Segment {seg['segment_id']}...", flush=True)
            duration = get_audio_duration(seg["audio_path"])
            
            # If there is feedback, use it to fix the code
            user_feedback = seg.get("feedback", "")
            
            prompt = template.format(
                duration=round(duration, 1),
                visual_desc=seg["visual_desc"],
                narration=seg["narration"],
                label=seg.get("label", "Science")
            )
            
            if user_feedback:
                print(f"  -> Incorporating Video Feedback: '{user_feedback}'")
                prompt += f"\n\nCRITICAL USER FEEDBACK TO FIX: {user_feedback}\nEnsure the new code implements this fix."
                
            code = chat(model_name, prompt)
            code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
            
            if "Hello, Manim" in code or len(code) < 200:
                print(f"  -> [Warning] Hallucination detected for Seg {seg['segment_id']}, retrying...", flush=True)
                code = chat(model_name, prompt + "\n\nWARNING: DO NOT write 'Hello Manim'. Follow the visual strictly.")
                code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()

            seg["manim_code"] = code
            seg["feedback"] = "" # Clear feedback after using it
            print(f"  -> Code generated for Segment {seg['segment_id']}.", flush=True)
            
    return {"segments": segments}
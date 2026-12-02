# import os
# import re
# import shutil
# import subprocess
# from src.state.models import PipelineState
# from config.settings import PROJECT_ROOT

# def get_duration(filepath: str) -> float:
#     cmd = [
#         "ffprobe", "-v", "error", "-show_entries", "format=duration",
#         "-of", "default=noprint_wrappers=1:nokey=1", filepath
#     ]
#     result = subprocess.run(cmd, capture_output=True, text=True, check=True)
#     return float(result.stdout.strip())

# def clean_filename(text: str) -> str:
#     # Extract a clean filename from the content (first 3-4 words)
#     words = re.sub(r'[^a-zA-Z0-9\s]', '', text).split()
#     topic = "_".join(words[:3]).lower()
#     return topic if topic else "final_video"

# def final_render(state: PipelineState) -> dict:
#     segments = state["segments"]
#     output_dir = os.path.join(PROJECT_ROOT, "workspace", "output")
#     os.makedirs(output_dir, exist_ok=True)
    
#     # 1. Build the final filename based on content
#     topic_name = clean_filename(state["content"])
#     final_output = os.path.join(output_dir, f"{topic_name}.mp4")
    
#     # 2. Concat Videos
#     video_list = os.path.join(output_dir, "v_list.txt")
#     with open(video_list, "w") as f:
#         for seg in segments:
#             f.write(f"file '{seg['video_path']}'\n")
    
#     temp_video = os.path.join(output_dir, "temp_full_video.mp4")
#     subprocess.run([
#         "ffmpeg", "-y", "-f", "concat", "-safe", "0",
#         "-i", video_list, "-c", "copy", temp_video
#     ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
#     # 3. Concat Audios
#     audio_list = os.path.join(output_dir, "a_list.txt")
#     with open(audio_list, "w") as f:
#         for seg in segments:
#             f.write(f"file '{seg['audio_path']}'\n")
    
#     temp_audio = os.path.join(output_dir, "temp_full_audio.wav")
#     subprocess.run([
#         "ffmpeg", "-y", "-f", "concat", "-safe", "0",
#         "-i", audio_list, "-c", "copy", temp_audio
#     ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
#     vid_dur = get_duration(temp_video)
#     aud_dur = get_duration(temp_audio)
#     ratio = aud_dur / vid_dur if vid_dur > 0 else 1.0
    
#     print(f"\nMerging final output to: {final_output}")

#     # 4. Merge with sync
#     cmd = [
#         "ffmpeg", "-y",
#         "-i", temp_video,
#         "-i", temp_audio,
#         "-filter_complex", f"[0:v]setpts={ratio}*PTS[v]",
#         "-map", "[v]",
#         "-map", "1:a",
#         "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p",
#         "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
#         "-shortest",
#         final_output
#     ]
    
#     subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
#     # 5. CLEANUP: Delete all intermediate files
#     print("Cleaning up intermediate files...")
    
#     # Delete concatenation lists and temp files
#     for temp_file in [video_list, audio_list, temp_video, temp_audio]:
#         if os.path.exists(temp_file):
#             os.remove(temp_file)
            
#     # Delete individual segment videos (workspace/media/videos/scene_X)
#     media_dir = os.path.join(PROJECT_ROOT, "workspace", "media", "videos")
#     if os.path.exists(media_dir):
#         shutil.rmtree(media_dir)
        
#     # Delete individual segment audios (workspace/audio/seg_X.wav)
#     audio_dir = os.path.join(PROJECT_ROOT, "workspace", "audio")
#     if os.path.exists(audio_dir):
#         shutil.rmtree(audio_dir)

#     print(f"🎉 Final video saved cleanly at: {final_output}")
#     return {"final_video_path": final_output}



import os
import subprocess
from src.state.models import PipelineState
from config.settings import PROJECT_ROOT

def get_duration(filepath: str) -> float:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", filepath]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(result.stdout.strip())

def final_render(state: PipelineState) -> dict:
    print("\n[NODE] Starting FFmpeg Final Render...", flush=True)
    segments = state["segments"]
    output_dir = os.path.join(PROJECT_ROOT, "workspace", "output")
    os.makedirs(output_dir, exist_ok=True)
    
    project_id = state.get("project_id", "final_video")
    # Use project_id for the actual file to ensure the frontend always finds it
    final_output = os.path.join(output_dir, f"{project_id}.mp4") 
    
    video_list = os.path.join(output_dir, "v_list.txt")
    with open(video_list, "w") as f:
        for seg in segments:
            f.write(f"file '{seg['video_path']}'\n")
    
    temp_video = os.path.join(output_dir, "temp_full_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", video_list, "-c", "copy", temp_video], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    audio_list = os.path.join(output_dir, "a_list.txt")
    with open(audio_list, "w") as f:
        for seg in segments:
            f.write(f"file '{seg['audio_path']}'\n")
    
    temp_audio = os.path.join(output_dir, "temp_full_audio.wav")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", audio_list, "-c", "copy", temp_audio], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    vid_dur = get_duration(temp_video)
    aud_dur = get_duration(temp_audio)
    ratio = aud_dur / vid_dur if vid_dur > 0 else 1.0
    
    cmd = [
        "ffmpeg", "-y", "-i", temp_video, "-i", temp_audio,
        "-filter_complex", f"[0:v]setpts={ratio}*PTS[v]",
        "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-shortest", final_output
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    for temp_file in [video_list, audio_list, temp_video, temp_audio]:
        if os.path.exists(temp_file):
            os.remove(temp_file)
            
    print(f"  -> Final video saved: {final_output}", flush=True)
    
    # We also pass the dynamic title for the download button
    return {
        "final_video_path": final_output,
        "final_video_filename": f"{project_id}.mp4",
        "video_title": f"science_video"
    }
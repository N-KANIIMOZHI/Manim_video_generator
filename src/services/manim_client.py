import subprocess
from pathlib import Path
from config.settings import PROJECT_ROOT

MANIM_IMAGE = "manimcommunity/manim"

def render(scene_file: str, scene_name: str, quality: str = "low") -> tuple[bool, str]:
    scene_path = Path(scene_file).resolve()
    workspace_dir = Path(PROJECT_ROOT) / "workspace"
    
    rel_path = scene_path.relative_to(workspace_dir)
    container_scene_path = f"/manim/{rel_path}"
    
    quality_flag = "-ql" if quality == "low" else "-qh"

    # Added --media_dir to force output into a predictable location
    cmd = [
        "docker", "run", "--rm",
        "-v", f"{workspace_dir}:/manim",
        "-w", "/manim",
        MANIM_IMAGE,
        "manim", container_scene_path, scene_name, quality_flag, "--media_dir", "/manim/media"
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        return False, e.stderr
    
    stem = scene_path.stem
    quality_dir = "480p15" if quality == "low" else "1080p60"
    mp4_path = workspace_dir / "media" / "videos" / stem / quality_dir / f"{scene_name}.mp4"
    
    if not mp4_path.exists():
        return False, f"Manim finished, but the output file was not found at {mp4_path}. Check if the class name inside the code is exactly '{scene_name}'."
        
    return True, str(mp4_path)
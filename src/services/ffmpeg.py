import subprocess
from pathlib import Path

def concat_files(file_list: list[str], output: str, file_type: str = "video"):
    """Concatenate video or audio files using concat demuxer."""
    list_path = Path(output).with_suffix(".txt")
    with open(list_path, "w") as f:
        for p in file_list:
            f.write(f"file '{Path(p).resolve()}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(list_path),
        "-c", "copy",
        output,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    list_path.unlink()
    return output

def merge_audio_video(video_path: str, audio_path: str, output: str):
    """Merge video and audio streams."""
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy", "-c:a", "aac",
        "-shortest",
        output,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return output
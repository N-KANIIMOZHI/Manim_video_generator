import os
from src.services.manim_client import render

# Build an absolute path to avoid problems caused by execution directory
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene_path = os.path.join(base_dir, "tests", "test_scene.py")

mp4 = render(scene_path, "TestScene")
print("Video rendered:", mp4)
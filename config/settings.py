# import os
# from dotenv import load_dotenv

# # Get the project root directory (go up one level from config/)
# PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
# TTS_MODEL = os.getenv("TTS_MODEL", "chatterbox")
# MANIM_RENDER_QUALITY = os.getenv("MANIM_RENDER_QUALITY", "low")


import os
from dotenv import load_dotenv

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
TTS_MODEL = os.getenv("TTS_MODEL", "chatterbox")
MANIM_RENDER_QUALITY = os.getenv("MANIM_RENDER_QUALITY", "low")

# Import models dynamically from the new config
from config.models import MODELS
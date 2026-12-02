import os
import torch
import soundfile as sf
from chatterbox.tts import ChatterboxTTS

_model = None

def _get_model():
    global _model
    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _model = ChatterboxTTS.from_pretrained(device=device)
    return _model

def synthesize(text: str, output_path: str):
    """Synthesize speech with a dramatic, educational tone."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    model = _get_model()
    
    # Lowering cfg_weight makes the voice slower and more deliberate (educational)
    # Adding periods to the text forces the TTS to take natural pauses
    text_with_pauses = text.replace(". ", ". ... ").replace("!", "! ... ")
    
    wav = model.generate(
        text_with_pauses, 
        exaggeration=0.6,  # Slightly more expressive
        cfg_weight=0.3     # Slower, more deliberate pacing
    )
    
    audio_np = wav.squeeze().cpu().numpy()
    sf.write(output_path, audio_np, model.sr)
    return output_path
from src.services.tts import synthesize

path = synthesize("Magnets have two poles, north and south.", "workspace/audio/test_tts.wav")
print("Audio saved:", path)
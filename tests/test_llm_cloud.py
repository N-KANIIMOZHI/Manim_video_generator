from src.services.llm import chat

# resp = chat("openai/gpt-oss-120b", "Say 'ok' and nothing else.") llama-3.3-70b-versatile
resp = chat("qwen/qwen3.8-27b", "Say 'ok' and nothing else.")
print("LLM response:", resp)
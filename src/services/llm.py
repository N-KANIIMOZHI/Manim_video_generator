# # import httpx
# # from config.settings import GROQ_API_KEY, GROQ_BASE_URL

# # def chat(model: str, prompt: str) -> str:
# #     resp = httpx.post(
# #         f"{GROQ_BASE_URL}/chat/completions",
# #         headers={
# #             "Authorization": f"Bearer {GROQ_API_KEY}",
# #             "Content-Type": "application/json",
# #         },
# #         json={
# #             "model": model,
# #             "messages": [{"role": "user", "content": prompt}],
# #             "temperature": 0.7,
# #             "max_tokens": 2048,
# #         },
# #         timeout=120,
# #     )
# #     resp.raise_for_status()
# #     return resp.json()["choices"][0]["message"]["content"]


# from ollama import Client

# # Connect to your local GPU server
# client = Client(host='http://192.168.12.125:11434')

# def chat(model: str, prompt: str) -> str:
#     """
#     Ignores the model string passed by the pipeline and forces 'gemma4:26b'.
#     Returns the plain text response.
#     """
#     response = client.chat(
#         model='gemma4:26b',
#         messages=[{'role': 'user', 'content': prompt}],
#         options={
#             "temperature": 0.2, # Lower temperature for more precise code generation
#         }
#     )
#     return response['message']['content']

import os
from ollama import Client

# Connect to your local GPU server
client = Client(host='http://192.168.12.125:11434')

def chat(model: str, prompt: str) -> str:
    """
    Sends a prompt to the specified local Ollama model.
    """
    try:
        response = client.chat(
            model=model,
            messages=[{'role': 'user', 'content': prompt}],
            options={
                "temperature": 0.2, # Low temperature for precise code generation
            }
        )
        return response['message']['content']
    except Exception as e:
        print(f"❌ Ollama Error ({model}): {e}", flush=True)
        raise e
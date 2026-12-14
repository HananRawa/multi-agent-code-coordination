"""Small helper for talking to the local Ollama model.

Ollama runs a local server (default http://localhost:11434). No internet or
external API is used, which matches the project's local-only rule.
"""
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5-coder:7b"


def ask(prompt, system=None, model=MODEL, timeout=300):
    """Send a prompt to the local model and return its reply as a string.

    temperature 0 makes answers as repeatable as possible, which is useful
    when we later evaluate the reviewer.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0},
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=timeout)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot reach Ollama. Open the Ollama app (or run 'ollama serve') and try again."
        )
    return response.json()["message"]["content"]

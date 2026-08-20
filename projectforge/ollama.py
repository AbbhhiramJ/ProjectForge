import json
from urllib import request

BASE_URL = "http://localhost:11434/api/generate"

def generate(prompt: str, model: str = "qwen2.5-coder:7b") -> str:
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = request.Request(BASE_URL, data=payload, headers={"Content-Type": "application/json"})
    with request.urlopen(req, timeout=600) as response:
        return json.loads(response.read().decode())["response"]
